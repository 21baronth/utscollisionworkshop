# Baron's Under the Sand Collision Workshop

Version **1.0.4** is a Windows editor for vehicle collision in *UNDER the SAND*. Load a stock or modded vehicle, edit its collision shapes in a 3D preview, and export a separate PAK patch.

## Run from source

Use Windows x64 with a local copy of the game and Python with Tcl/Tk. The tested build uses Python 3.14.1. From the repository folder, run these commands in PowerShell.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe editor.py
```

The editor searches Steam libraries on startup. If prompted, select the **UNDER the SAND** folder that contains `UnderTheSandREDUX\Content\Paks`. You can change this in **Source → Choose game folder**. Install any vehicle mods you want to edit on the same PC. Convex cooking uses the game's own PhysX libraries.

## Edit a vehicle

1. Select a mesh under **Vehicles**. Check **Source** for the asset that will receive your edits. Some vehicles use a separate collision chassis beneath the visible body.
2. Click a part to focus it. Drag to move it, or hold **Shift** to lock movement to one axis. Drag the colored squares to resize. **Shift** while resizing keeps the proportions. **Esc** cancels the drag.
3. Right-click to add or paste at the pointer, at the current focus depth. Use **Transform** for precise dimensions in centimetres and **Physics** for collision mode and mass.
4. Choose **Lock and hide** to protect a finished part. Select its row in the parts list to see its gold outline while it stays locked. Use **Unlock and show** to edit it again.
5. Save a project with **Ctrl+S**. Reopening requires the original source PAK at its saved path with the same asset fingerprint.

Drag empty space to orbit, right-drag to pan and scroll to zoom. The arrow keys move the selected part along X and Y. Page Up and Page Down move it vertically. Hold Shift for a finer step. Undo and redo use Ctrl+Z and Ctrl+Y.

Under **Tools**, generate boxes from the wireframe, merge overlapping boxes, simplify to a target count, or clear all unlocked parts. Simplification can fill openings and affect handling. Inspect the result before exporting. **Visibility → Fast navigation** reduces preview detail while the camera moves.

## Export and revert

**Export PAK** writes a separate patch. Close the game, copy the patch into `UnderTheSandREDUX\Content\Paks`, and keep the original vehicle mod installed. Remove the patch to revert. Edited PAKs contain game-derived content. The repository includes no game assets or saved vehicle projects.

The editor supports the game's unencrypted stock V11 and uncompressed mod V8 PAKs. Loose cooked assets are for inspection. Export from a PAK to preserve the package path. The preview does not simulate vehicle physics or attached parts.

## Build the portable edition

Run `.\.venv\Scripts\python.exe build_portable.py` from a standard 64-bit Windows Python installation with the dependencies above. The script writes a ZIP under `dist` with the interpreter, libraries, license notices, launcher and installer. Extract the whole ZIP, then run **Install.cmd** for a desktop shortcut or **Launch Collision Workshop.cmd** to run directly. The installer copies files into `%LOCALAPPDATA%\Programs\UTSCollisionWorkshop`.

## Tests

Run `.\.venv\Scripts\python.exe -m unittest discover -s tests`. The full suite opens editor windows and uses local game assets, including Camper Mini, Sierra and Wagon. It checks editing, locked outlines, geometry and PAK round trips. Gameplay and frame rate require separate in-game testing.

Built with assistance from OpenAI Codex and the universal-modder workflow.
