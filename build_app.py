"""Pack the viewer and Sculta into one portable app in dist/. Run on the system you build for.

    python -m pip install -r requirements-app.txt
    python fetch_vendor.py
    python build_app.py [path-to-sculta]
"""
import os
import shutil
import sys
import urllib.request
from pathlib import Path

import PyInstaller.__main__

HERE = Path(__file__).resolve().parent
LICENCE = "https://raw.githubusercontent.com/wrong-nebula/sculta/main/LICENSE"

sculta = sys.argv[1] if len(sys.argv) > 1 else shutil.which("sculta")
if not sculta or not Path(sculta).is_file():
    sys.exit("Sculta was not found. Pass the path to the sculta program.")
# The npm install puts a script on PATH, which cannot run without Node.js.
with open(sculta, "rb") as program:
    if program.read(2) not in (b"MZ", b"\x7fE", b"\xcf\xfa", b"\xca\xfe"):
        sys.exit(f"{sculta} is a script, not the program itself. Pass the path to the program from a Sculta release.")
if not (HERE / "vendor" / "three.module.min.js").is_file():
    sys.exit("Run first: python fetch_vendor.py")

# Sculta's MIT licence has to travel with the copy packed into the app.
notice = HERE / "build" / "sculta-licence" / "LICENSE"
if not notice.is_file():
    notice.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(LICENCE, timeout=60) as reply:
        notice.write_bytes(reply.read())

data = [("index.html", "."), ("vendor", "vendor"), ("LICENSE", "."), (notice, "sculta-licence")]
# The header's cube, for the exe and its window. Other systems need their own icon format.
icon = ["--icon", str(HERE / "icon.ico")] if os.name == "nt" else []
PyInstaller.__main__.run([
    *icon,
    str(HERE / "app.py"), "--name", "Sculta Viewer", "--onefile", "--windowed", "--noconfirm", "--clean",
    "--distpath", str(HERE / "dist"), "--workpath", str(HERE / "build"), "--specpath", str(HERE / "build"),
    "--add-binary", f"{Path(sculta).resolve()}{os.pathsep}.",
    *[arg for source, target in data for arg in ("--add-data", f"{HERE / source}{os.pathsep}{target}")],
])
