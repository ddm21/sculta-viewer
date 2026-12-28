"""Open the Sculta viewer in the browser. Safe to run repeatedly; returns at once.

    python view.py [file-or-folder]   show this model or folder
    python view.py --stop             stop the background server
"""
import json
import os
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


def main():
    args = sys.argv[1:]
    if args == ["--stop"]:
        print("Viewer stopped." if call("/stop", {}) is not None else "Viewer was not running.")
        return
    target = Path(args[0]).resolve() if args else None
    if target and not target.exists():
        sys.exit(f"Not found: {target}")
    if not (HERE / "vendor" / "three.module.min.js").exists():
        sys.exit(f"Run {HERE / 'fetch-vendor.ps1'} once first.")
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
