"""Open the Sculta viewer in the browser. Safe to run repeatedly; returns at once.

    python view.py [file-or-folder]   show this model or folder
    python view.py --stop             stop the background server
    python view.py --check            report what is installed or missing
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORT = 8765
URL = f"http://localhost:{PORT}"


def call(path, data=None):
    """JSON reply from the running viewer, or None if nothing is listening."""
    request = urllib.request.Request(
        f"http://127.0.0.1:{PORT}{path}", data=None if data is None else json.dumps(data).encode(),
        headers={"X-Sculta-Viewer": "1"},
    )
    # No proxy: the viewer is always on this computer.
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=10) as reply:
            return json.load(reply)
    except (OSError, ValueError):
        return None


def start(target):
    command = [sys.executable, str(HERE / "serve.py"), str(target), str(PORT)]
    quiet = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.name != "nt":
        return subprocess.Popen(command, start_new_session=True, **quiet)
    flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    try:  # outlive the agent's command where the system allows it
        return subprocess.Popen(command, creationflags=flags | subprocess.CREATE_BREAKAWAY_FROM_JOB, **quiet)
    except OSError:
        return subprocess.Popen(command, creationflags=flags, **quiet)


def check():
    """One line per prerequisite. Exit code 1 if a required one is missing."""
    sculta = shutil.which("sculta")
    version = ""
    if sculta:
        try:
            run = subprocess.run([sculta, "--version"], capture_output=True, text=True, timeout=30)
            version = run.stdout.strip() if run.returncode == 0 else ""
        except (OSError, subprocess.TimeoutExpired):
            pass
    try:
        import tkinter  # noqa: F401
        picker = True
    except ImportError:
        picker = False
    rows = [  # name, ok, required, what to report
        ("Python 3.9+", sys.version_info >= (3, 9), True, sys.version.split()[0]),
        ("Sculta", bool(version), True, f"{version} at {sculta}" if version else "not on PATH or not runnable"),
        ("3D library", (HERE / "vendor" / "three.module.min.js").exists(), True, "vendor/ (python fetch_vendor.py)"),
        ("File picker", picker, False, "tkinter, for the Open buttons"),
    ]
    for name, ok, required, note in rows:
        print(f"{'OK     ' if ok else 'MISSING' if required else 'OPTIONAL'}  {name}: {note}")
    running = call("/ping") is not None
    print(f"Viewer: {'running at ' + URL if running else 'not running'}")
    sys.exit(0 if all(ok for _, ok, required, _ in rows if required) else 1)


def main():
    args = sys.argv[1:]
    if args == ["--check"]:
        check()
    if args == ["--stop"]:
        print("Viewer stopped." if call("/stop", {}) is not None else "Viewer was not running.")
        return
    target = Path(args[0]).resolve() if args else None
    if target and not target.exists():
        sys.exit(f"Not found: {target}")
    if not (HERE / "vendor" / "three.module.min.js").exists():
        sys.exit(f"Run once first: python {HERE / 'fetch_vendor.py'}")
    saved = HERE / "last-folder.txt"
    last = Path(saved.read_text(encoding="utf-8")) if saved.exists() else None
    folder = last if last and last.is_dir() else Path.cwd()

    running = call("/ping")
    if running is None:
        start(target or folder)
        for _ in range(50):
            time.sleep(0.1)
            running = call("/ping")
            if running:
                break
        else:
            sys.exit(f"The viewer did not start. Run: python {HERE / 'serve.py'}")
    elif target and call("/open", {"path": str(target)}) is None:
        sys.exit("The viewer is running but did not accept the folder.")

    if not running["viewing"]:  # a tab that is already open follows along by itself
        webbrowser.open(URL)
    print(f"Sculta viewer: {URL}" + (f"  (showing {target})" if target else ""))


main()
