"""Live viewer for Sculta scripts and 3D model files. Usage: python serve.py [file-or-folder] [port]."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

HERE = Path(__file__).resolve().parent
ROOT = None  # the watched folder; nothing is kept once the viewer is closed
MESHES = (".stl", ".3mf", ".glb", ".obj")
EXPORTS = ("stl", "3mf", "obj", "glb")
ONLY = None  # set when a single file is opened: nothing else is listed
OUT = Path(tempfile.mkdtemp(prefix="sculta-viewer-"))
LOCK = threading.Lock()
DIALOG = threading.Lock()
BUILDS = {}  # full path -> build result
TABS = set()  # ids of the open browser tabs
SEEN = 0.0  # when a browser tab last asked for the state
LIMIT = 2000  # keeps a very large folder, such as a whole drive, from stalling the viewer


def scripts():
    found = {}
    if ROOT is None:
        return found
    if ONLY:
        return {ONLY.name: ONLY} if ONLY.is_file() else found
    for folder, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        for name in names:
            if name.lower().endswith(".sculta") and len(found) < LIMIT:
                path = Path(folder, name)
                found[path.relative_to(ROOT).as_posix()] = path
    return found


# tkinter must own the main thread, so the file picker runs in its own process.
PICKER = """
import sys, tkinter
from tkinter import filedialog
window = tkinter.Tk()
window.withdraw()
window.attributes("-topmost", True)
if sys.argv[1] == "folder":
    path = filedialog.askdirectory(parent=window, initialdir=sys.argv[2])
else:
    path = filedialog.askopenfilename(parent=window, initialdir=sys.argv[2], filetypes=[("Models and scripts", "*.sculta *.stl *.3mf *.glb *.obj")])
sys.stdout.buffer.write((path or "").encode("utf-8"))
"""


def sculta():
    """The copy packed inside the desktop app, else the one on PATH.

    A full path, so that the sculta.cmd npm installs on Windows is found too.
    """
    packed = HERE / ("sculta.exe" if os.name == "nt" else "sculta")
    return str(packed) if packed.is_file() else shutil.which("sculta") or "sculta"


def show(path):
    """Watch a folder and everything under it, or one file alone."""
    global ROOT, ONLY
    ROOT = path if path.is_dir() else path.parent
    ONLY = None if path.is_dir() else path


def forget():
    """Drop the folder and the built models, unless a tab is open again (a reload)."""
    global ROOT, ONLY
    with LOCK:
        if TABS:
            return
        ROOT = ONLY = None
        BUILDS.clear()
        for built in OUT.glob("*.glb"):
            built.unlink(missing_ok=True)


def pick(kind):
    run = subprocess.run([sys.executable, "-c", PICKER, kind, str(ROOT or Path.home())], capture_output=True, check=True)
    return run.stdout.decode("utf-8")


def open_path(kind):
    """Switch the watched folder. Returns the chosen file name, or None if cancelled."""
    with DIALOG:
        chosen = pick(kind)
    if not chosen:
        return None
    path = Path(chosen).resolve()
    show(path)
    return "" if kind == "folder" else path.name


def convert(path, out):
    """Run Sculta to turn a script or model file into the format that out is named for."""
    if path.suffix.lower() == ".sculta":
        command = [sculta(), "eval", "--scene", "--fs-root", str(ROOT), "--out", str(out), str(path)]
    else:
        command = [sculta(), "convert", str(path), "-o", str(out)]
        # STL and OBJ files carry no units; slicers and CAD read them as millimetres.
        if path.suffix.lower() in (".stl", ".obj"):
            command += ["--from-unit", "mm"]
        if out.suffix.lower() in (".stl", ".obj"):
            command += ["--to-unit", "mm"]
    try:
        run = subprocess.run(
            command, cwd=path.parent, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=60, stdin=subprocess.DEVNULL,
            # The desktop app has no console: do not let each build open one.
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        return run.returncode == 0 and out.exists(), (run.stdout + run.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as error:
        return False, str(error)


def build(path):
    """Re-evaluate only when the file changed. A failed build keeps the last good model."""
    with LOCK:
        mtime = path.stat().st_mtime_ns
        old = BUILDS.get(path)
        if old and old["mtime"] == str(mtime):
            return old
        glb = OUT / f"{abs(hash((path, mtime)))}.glb"
        ok, log = convert(path, glb)
        BUILDS[path] = {
            "mtime": str(mtime),  # string: too large for a JavaScript number
            "ok": ok,
            "log": log,
            "model": glb.name if ok else (old or {}).get("model"),
        }
        return BUILDS[path]


class Handler(BaseHTTPRequestHandler):
    def send(self, body, kind="application/json", status=200, download=None):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if download:
            self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(download))
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        # Blocks other websites from reaching this server through DNS rebinding.
        return self.headers.get("Host", "").split(":")[0] in ("localhost", "127.0.0.1")

    def do_GET(self):
        global SEEN
        if not self.local():
            return self.send({}, status=403)
        url = urlparse(self.path)
        if url.path == "/ping":
            return self.send({"viewing": time.monotonic() - SEEN < 5})
        if url.path == "/":  # the desktop app adds ?app
            return self.send((HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        if url.path.startswith("/vendor/"):
            vendor = HERE / "vendor"
            asset = (HERE / url.path.lstrip("/")).resolve()
            if asset.is_relative_to(vendor) and asset.is_file():
                return self.send(asset.read_bytes(), "text/javascript; charset=utf-8")
        if url.path.startswith("/model/"):
            glb = OUT / Path(url.path).name
            if glb.is_file():
                return self.send(glb.read_bytes(), "model/gltf-binary")
        if url.path == "/export":
            query = parse_qs(url.query)
            path = scripts().get(query.get("file", [""])[0])
            kind = query.get("format", [""])[0]
            if not path or kind not in EXPORTS:
                return self.send({"error": "unknown file or format"}, status=404)
            with tempfile.TemporaryDirectory(dir=OUT) as folder:
                out = Path(folder, f"{path.stem}.{kind}")
                ok, log = convert(path, out)
                if not ok:
                    return self.send({"error": log}, status=500)
                return self.send(out.read_bytes(), "application/octet-stream", download=out.name)
        if url.path == "/state":
            query = parse_qs(url.query)
            SEEN = time.monotonic()
            if "tab" in query:  # sent by the page, not by scripts reading the state
                TABS.add(query["tab"][0])
            files = scripts()
            name = query.get("file", [""])[0]
            newest = max(files, key=lambda n: files[n].stat().st_mtime_ns, default="")
            name = name if name in files else newest
            state = {"files": sorted(files), "file": name, "newest": newest, "root": str(ROOT or "")}
            if name:
                state.update(build(files[name]))
            return self.send(state)
        self.send({}, status=404)

    def do_POST(self):
        # The custom header cannot be sent cross-site without a CORS preflight, which we refuse.
        if not self.local() or self.headers.get("X-Sculta-Viewer") != "1" or self.path not in ("/open", "/close", "/stop"):
            return self.send({}, status=403)
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/stop":
            self.send({})
            return threading.Thread(target=self.server.shutdown).start()
        if self.path == "/close":  # a tab was closed or reloaded
            TABS.discard(data.get("tab"))
            if not TABS:  # wait a moment: a reload asks again straight away
                threading.Timer(3, forget).start()
            return self.send({})
        if self.path == "/open" and "path" in data:  # sent by view.py
            target = Path(data["path"]).resolve()
            if not target.exists():
                return self.send({"error": "not found"}, status=404)
            show(target)
            return self.send({})
        kind = "folder" if data.get("kind") == "folder" else "file"
        try:
            name = open_path(kind)
        except (OSError, subprocess.CalledProcessError):
            return self.send({"error": "no file picker: Python needs tkinter (see SETUP.md), or run view.py <path>"}, status=500)
        self.send({"file": name})

    def log_message(self, *args):
        pass


def serve(port):
    """A server ready to run. Port 0 picks a free one."""
    # Windows would otherwise let a second server share the port.
    ThreadingHTTPServer.allow_reuse_address = sys.platform != "win32"
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    args = [a for a in sys.argv[1:] if a != "--open"]
    port = int(args[1]) if len(args) > 1 else 8765
    if args and args[0]:
        show(Path(args[0]).resolve())
    print(f"Sculta viewer: http://localhost:{port}  (watching {ROOT or 'nothing yet'})", flush=True)
    server = serve(port)
    if "--open" in sys.argv:
        webbrowser.open(f"http://localhost:{port}")
    server.serve_forever()
    shutil.rmtree(OUT, ignore_errors=True)


if __name__ == "__main__":
    main()
