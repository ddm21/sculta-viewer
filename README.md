# Sculta viewer

**Why:** watch a Sculta model change while the AI (or you) writes it, like OpenSCAD: code on the left, 3D preview on the right.

## Setup

Works on Windows, macOS and Linux with Python and [Sculta](https://github.com/wrong-nebula/sculta). Follow [`SETUP.md`](SETUP.md), or open the folder in an AI coding agent and say "Set up this viewer by following SETUP.md" (its instructions are in [`AGENTS.md`](AGENTS.md)).

## Run

Double-click `Open Viewer.pyw` (Windows) or `Open Viewer.command` (macOS), or run `python view.py <file-or-folder>` (`python3` on macOS and Linux). `view.py --stop` stops it. Do not open `index.html` directly: it needs the server.

## Features

- Opens `.sculta` scripts, and `.stl`, `.3mf`, `.glb` and `.obj` models (view only). STEP files are not supported.
- Click the model to see its overall bounding box and X, Y, Z sizes in mm or cm. Click empty space to hide it.
- "Export" downloads the shown model as STL, 3MF, OBJ or GLB. Bodies you have hidden are included.
- "Open folder" and "Open file" use your system's file picker. A folder lists every supported file under it (up to 2000).
- "Follow latest change" shows whichever `.sculta` file was saved last.
- Ctrl+S saves your edits to the file. It refuses if the file changed on disk meanwhile.
- A failed build shows the error and keeps the last good model.
- CAD-style controls: view cube, Home and Fit, an orthographic view, edges, wireframe, grid, show or hide each body, a draggable divider, and an arrow button that hides the script and console.

- "Section" cuts the model along X, Y or Z. Drag the arrow (red X, green Y, blue Z; yellow when you can grab it) or the slider; "Flip" keeps the other side.

## Limits

- It shows saved `.sculta` files only. Sculta MCP `eval` calls keep the script in memory, so an AI must write the file for the model to appear.
- A file that only defines helpers, with no parts, shows as a failed build.
- Works offline. three.js 0.170.0 lives in `vendor/` (not in git); `fetch_vendor.py` downloads it again.

## Licence

MIT, see `LICENSE`. three.js, downloaded by `fetch_vendor.py`, is also MIT.

## Status (2026-12-28)

Tested on Windows. **macOS and Linux have not been run yet.** The system file picker, the Export menu and the npm build of Sculta have not been tried.
