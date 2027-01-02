"""The viewer in its own desktop window. Usage: python app.py [file-or-folder].

build_app.py packs this into a portable app. It needs pywebview (requirements-app.txt).
"""
import shutil
import sys
import threading
from pathlib import Path

import webview

import serve

TYPES = ("Models and scripts (*.sculta;*.stl;*.3mf;*.glb;*.obj)",)


def main():
    if len(sys.argv) > 1 and Path(sys.argv[1]).exists():  # a file or folder dropped on the app
        serve.show(Path(sys.argv[1]).resolve())
    server = serve.serve(0)  # a free port, so the browser viewer can run alongside
    threading.Thread(target=server.serve_forever, daemon=True).start()
    webview.settings["ALLOW_DOWNLOADS"] = True  # for Export
    window = webview.create_window(
        "Sculta viewer", f"http://localhost:{server.server_port}/?app", width=1280, height=800,
        min_size=(720, 480), text_select=True,
    )

    def pick(kind):
        """The window's own dialog: the packed app has no separate Python to run tkinter in."""
        start = str(serve.ROOT or Path.home())
        if kind == "folder":
            chosen = window.create_file_dialog(webview.FileDialog.FOLDER, directory=start)
        else:
            chosen = window.create_file_dialog(webview.FileDialog.OPEN, directory=start, file_types=TYPES)
        return chosen[0] if chosen else ""

    serve.pick = pick
    try:
        webview.start()  # returns when the window is closed
    finally:
        server.shutdown()
        shutil.rmtree(serve.OUT, ignore_errors=True)


if __name__ == "__main__":
    main()
