# UDIM Builder

UDIM Builder checks your source textures, shows how the tiles will be laid out, builds the PNGs Unreal uses, and leaves a build file for the Unreal importer.

## Setup

Install Python, make sure `python` is on `PATH`, then run `UdimCombiner.bat`. It installs PySide6 and P4Python if they are missing. To install them yourself:

```text
python -m pip install -r requirements.txt
```

You can also open it from Unreal with `Tools > UDIM Tools > Open UDIM Builder`. Unreal asks you to point it at `UdimCombiner.bat` once, then remembers it in the project's `Saved/Config/Python/UDIMSettings.ini`. If `python` is not on `PATH`, add `UDIMPythonExecutable` to the same file:

```ini
[Settings]
UDIMScriptPath=D:\Art\UdimCombiner\UdimCombiner.bat
UDIMPythonExecutable=C:\Path\To\python.exe
```

## Workflow

1. Pick a texture set on the left. Green means ready, amber is a warning, red stops the build.
2. Check the Color, Normal and ORS thumbnails in their final UDIM positions.
3. Fix anything shown in red.
4. Generate the set.
5. In Unreal, run `Tools > UDIM Tools > Import Latest UDIM Build`.

`Build and Import UDIMs` does steps 4 and 5 for every set. Sets that fail are skipped, and the rest still import.

## Working with tiles

- **New / Edit** set up a set's folders and its Unreal settings, so you never edit a config by hand. For a new set, picking the source folder finds every `T_<name>_C.png`, `_N.png` and `_ORS.png` group and adds one tile each, in alphabetical order.
- **Drag a thumbnail** onto another tile to move it there. Tiles in between shift along, and Color, Normal and ORS move together.
- **Add tile** adds a tile from a PNG you pick. **Add tile by name** adds one before its maps exist, and it stays red until they do.
- **Edit tile** swaps in a different source PNG. **Remove tile** takes the tile out without deleting any PNGs.
- **Mark deprecated** swaps in the placeholder PNGs from `Resources` for that tile. Keep both the 8-bit and 16-bit placeholders in that folder.
- **Double-click** a thumbnail to open that PNG in your image editor, or right-click for `Open in default app (no checkout)`.
- **Resolution audit** outlines each thumbnail in Unreal's audit colour for its size, and shows its pixel size.

Your changes are a draft until you press `Save tile changes`, and `Revert` throws them away. Generating with unsaved changes warns instead of building, and the generated PNGs only change when you press Generate.

`Remove` on the left moves a set out of the list, so builds skip it. Your textures stay where they are.

## What blocks a build

In each channel, the first tile (UDIM 1001) sets whether that channel is 8-bit or 16-bit. A later tile at a different depth stops the build.

Source PNGs are copied as they are, so an sRGB tag never stops a build. On import, Color is saved with sRGB on, Normal and ORS with sRGB off.

Older files in the output folder are left alone. You get a warning when a stray tile could end up in one of the UDIM assets.

## Perforce

The builder syncs your sources before a build and checks out what it needs to change. It never submits or reverts anything.

- **Sources** are synced before generating. Files you have checked out are used as they are. The build stops if someone else has a source checked out, if it has been changed without a checkout, or if it is not in Perforce.
- **Configs** are checked out when you edit or remove a set. If someone else has it checked out, the edit is blocked and you are told who has it.
- **Build files** stay local and are never checked out.

Turn sync off only when you want to build from the files you have right now. That does not check them against the server, and Perforce cannot see another artist's unsaved work.
