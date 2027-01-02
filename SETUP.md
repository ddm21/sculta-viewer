# Setup

For Windows, macOS and Linux.

## Let an AI agent do it

Open this folder in your AI coding agent and say:

> Set up this viewer by following SETUP.md.

The agent follows the steps in [`AGENTS.md`](AGENTS.md): it checks what you have, tells you what is missing, and asks before it installs anything.

## What you need

| Need | Why | Required |
| :--- | :--- | :--- |
| Python 3.9 or newer | runs the viewer | yes |
| [Sculta](https://github.com/wrong-nebula/sculta) as `sculta` on `PATH` | builds the models | yes |
| A web browser with WebGL | shows the models | yes |
| Git | downloads and updates the viewer (or use GitHub's "Download ZIP") | no |
| tkinter (part of most Python installs) | the "Open folder" and "Open file" buttons | no |

## 1. Install what is missing

| | Windows | macOS | Linux (Debian, Ubuntu) |
| :--- | :--- | :--- | :--- |
| Python | `winget install Python.Python.3.13` | `brew install python` | `sudo apt install python3` |
| tkinter | included | `brew install python-tk` | `sudo apt install python3-tk` |
| Git | `winget install Git.Git` | `xcode-select --install` | `sudo apt install git` |

Sculta, one of:

- **Any system, with Node.js 18 or newer:** `npm install -g sculta-3d`
- **Release download:** get the file for your system from <https://github.com/wrong-nebula/sculta/releases/latest>, unpack it and put `sculta` in a folder on `PATH`.
  - Windows: `sculta-windows-x86_64.zip`
  - macOS: `sculta-macos-aarch64.tar.gz` (Apple silicon) or `sculta-macos-x86_64.tar.gz` (Intel)
  - Linux: `sculta-linux-x86_64-musl.tar.gz`, `sculta-linux-aarch64-musl.tar.gz`, or the `.deb`

Open a new terminal afterwards so that `PATH` is up to date.

## 2. Get the viewer

On Windows write `python`; on macOS and Linux write `python3`.

```
git clone https://github.com/ddm21/sculta-viewer.git
cd sculta-viewer
python3 fetch_vendor.py
python3 view.py --check
```

`fetch_vendor.py` downloads the 3D library once; after that the viewer works offline. `--check` prints `OK` or `MISSING` for each need.

## 3. Open it

| System | Double-click | Terminal |
| :--- | :--- | :--- |
| Windows | `Open Viewer.pyw` | `python view.py <file-or-folder>` |
| macOS | `Open Viewer.command` | `python3 view.py <file-or-folder>` |
| Linux | | `python3 view.py <file-or-folder>` |

It opens <http://localhost:8765> in your default browser. `view.py --stop` stops it.

## Build the portable app

Optional. In the viewer's folder, after `fetch_vendor.py` (Windows shown):

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-app.txt
.venv\Scripts\python build_app.py
```

The result is `dist\Sculta Viewer.exe`. It packs the `sculta` found on `PATH`; to pack another, add its path after `build_app.py`. It must be the program from a release download, not the script that npm installs. Build again after changing the viewer or updating Sculta.

A build only runs on the system it was made on. Only the Windows build has been tried.

## Problems

| Problem | Fix |
| :--- | :--- |
| Buttons do nothing | You opened `index.html` directly. Start it as in step 3. |
| "Sculta: MISSING" | Install Sculta, open a new terminal, run `--check` again. |
| "Open folder" reports no file picker | Install tkinter, or pass the path to `view.py`. |
| macOS will not run `Open Viewer.command` | Right-click it and choose Open. If you downloaded a ZIP, run `chmod +x "Open Viewer.command"` first. |
| The viewer did not start | Run `python3 serve.py` to see the error. Port 8765 may be in use. |
