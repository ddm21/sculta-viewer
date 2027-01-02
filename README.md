# Sculta viewer

**Why:** watch a Sculta model change while the AI (or you) writes it: console on the left, 3D preview on the right.

## Setup

Works on Windows, macOS and Linux with Python and [Sculta](https://github.com/wrong-nebula/sculta). Follow [`SETUP.md`](SETUP.md), or open the folder in an AI coding agent and say "Set up this viewer by following SETUP.md" (its instructions are in [`AGENTS.md`](AGENTS.md)).

## Run

Double-click `Open Viewer.pyw` (Windows) or `Open Viewer.command` (macOS), or run `python view.py <file-or-folder>` (`python3` on macOS and Linux). `view.py --stop` stops it. Do not open `index.html` directly: it needs the server.

## Features

- Opens `.sculta` scripts, and `.stl`, `.3mf`, `.glb` and `.obj` models (view only). STEP files are not supported.
- Click the model to see its overall bounding box and X, Y, Z sizes in mm or cm. Click empty space to hide it.
- "Export" downloads the shown model as STL, 3MF, OBJ or GLB. Bodies you have hidden are included.
- "Open folder" and "Open file" use your system's file picker. A folder lists every `.sculta` file under it, including nested folders, grouped by folder name (up to 2000). A file shows that file alone, and is how you open an `.stl`, `.3mf`, `.glb` or `.obj` model.
- "Follow latest change" shows whichever `.sculta` file was saved last.
- Nothing is remembered. The viewer starts empty unless you name a file or folder, and forgets it a few seconds after you close its last tab.
- The viewer never changes your files. Edit scripts in your own editor; the page follows each save.
- A failed build shows the error and keeps the last good model.
- CAD-style controls: view cube, Home and Fit, an orthographic view, edges, wireframe, a floor grid, a "Bed 256" button that highlights a 256 × 256 mm printer bed on it (centred under the model; the rest of the grid fades; both use 16 mm squares; no highlight when viewed from below), show or hide each body (click the Bodies heading to fold the list away), change a body's colour in the preview (click its colour square to pick a shade or paste a hex code; files and exports are not changed), a draggable divider, and an arrow button that shows the console (closed at first).

- "Section" cuts the model along X, Y or Z. Drag the arrow (red X, green Y, blue Z; yellow when you can grab it) or the slider; "Flip" keeps the other side.

## Desktop app

`python build_app.py` packs the viewer and Sculta into `dist/Sculta Viewer.exe`: one file that runs without installing Python or Sculta. Copy it anywhere and double-click it, or drop a file or folder on it. How to build it: [`SETUP.md`](SETUP.md#build-the-portable-app).

- It uses the same page in its own window. Export asks where to save, and the mm/cm choice is not remembered.
- It needs Microsoft's WebView2, which Windows 11 includes.
- It does not answer on port 8765, so AI agents watch and control the browser viewer, not the app. Both can run at once.
- It contains [Sculta](https://github.com/wrong-nebula/sculta) (MIT) and its licence.

## Limits

- It shows saved `.sculta` files only. Sculta MCP `eval` calls keep the script in memory, so an AI must write the file for the model to appear.
- A file that only defines helpers, with no parts, shows as a failed build.
- Works offline. three.js 0.170.0 lives in `vendor/` (not in git); `fetch_vendor.py` downloads it again.

## Licence

MIT, see `LICENSE`. three.js, downloaded by `fetch_vendor.py`, is also MIT.

## Status (2027-01-02)

Tested on Windows, the desktop app included. **macOS and Linux have not been run yet.** The tkinter file picker of the browser viewer and the npm build of Sculta have not been tried.
