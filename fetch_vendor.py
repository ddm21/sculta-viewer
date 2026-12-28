"""Download the three.js files the viewer needs into vendor/ (ignored by git). Safe to re-run."""
import urllib.request
from pathlib import Path

# Pinned: newer three.js releases split the library into different files.
BASE = "https://cdn.jsdelivr.net/npm/three@0.170.0"
VENDOR = Path(__file__).resolve().parent / "vendor"
FILES = {
    "three.module.min.js": "build/three.module.min.js",
    "addons/controls/OrbitControls.js": "examples/jsm/controls/OrbitControls.js",
    "addons/loaders/GLTFLoader.js": "examples/jsm/loaders/GLTFLoader.js",
    "addons/utils/BufferGeometryUtils.js": "examples/jsm/utils/BufferGeometryUtils.js",
    "addons/environments/RoomEnvironment.js": "examples/jsm/environments/RoomEnvironment.js",
    "LICENSE": "LICENSE",
}

for name, source in FILES.items():
    out = VENDOR / name
    if out.exists():
        continue
    out.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(f"{BASE}/{source}", headers={"User-Agent": "sculta-viewer"})
    with urllib.request.urlopen(request, timeout=60) as reply:
        data = reply.read()
    part = out.with_name(out.name + ".part")
    part.write_bytes(data)
    part.replace(out)
print(f"Sculta viewer files are in {VENDOR}")
