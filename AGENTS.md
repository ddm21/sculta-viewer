# Sculta viewer: instructions for AI agents

You can set up, run, watch and troubleshoot this viewer for the user. Use `python` on Windows, `python3` on macOS and Linux.

## Set up

1. Run `python view.py --check`. If Python itself is missing, start at [`SETUP.md`](SETUP.md).
2. Tell the user what is `MISSING` and the command in `SETUP.md` for their system. **Ask before installing anything.**
3. Run `python fetch_vendor.py`, then `--check` again until the required lines are `OK`.

## Show a model

Save it to a file (`.sculta`, `.stl`, `.3mf`, `.glb`, `.obj`), then run

    python view.py <path to the file or its folder>

A folder lists its `.sculta` files only; to show a mesh, pass the file itself.

The command returns at once. The page follows later saves by itself. `.sculta` scripts must be saved files: models held in memory (Sculta MCP `eval`) do not appear.

## Watch and control (while the viewer runs)

| Need | Call |
| :--- | :--- |
| Is it installed and running? | `python view.py --check` |
| Build result and log for a file | `GET http://127.0.0.1:8765/state?file=<path relative to the watched folder>` |
| Export | `GET http://127.0.0.1:8765/export?file=<path>&format=stl\|3mf\|obj\|glb` |
| Stop | `python view.py --stop` |

After writing a script, read `/state` to see whether it built (`log` holds errors and sizes).

## Help the user

See "Problems" in [`SETUP.md`](SETUP.md). Features are listed in [`README.md`](README.md).

## Changing the code

Keep it working on Windows, macOS and Linux, keep it offline after setup, and keep `README.md` and `SETUP.md` current.
