# UDIM Builder - Python / PySide6
### UE 5

A standalone tool that turns a folder of per-asset textures into UDIM tile sets for Unreal, with an Unreal-side menu to import the result. Each project keeps its own copy of the tool and its own texture sets.

It validates the source PNGs, previews the tile layout before anything is generated, writes the Unreal-facing PNGs, and leaves a manifest the editor importer reads. Perforce support is built in: it syncs sources before a build and checks out the files it needs to change.

![image](../readme/udimBuilder.png)

> Most of this tool's code was written with an AI assistant.

## Requirements
- Python 3.10 or newer on `PATH`, with PySide6 for the UI and P4Python for the Perforce integration.
- `UdimCombiner.bat` installs both if they are missing, or install them yourself with `python -m pip install -r UdimCombiner/requirements.txt`.

## Install
- **The builder:** copy the whole `UdimCombiner` folder anywhere on disk. It runs on its own and does not need Unreal.
- **The Unreal menu:** copy `Python/UDIMTool.py` and `Python/UDIMPipeline.py` into your project's `Content/Python`, enable the **Python Editor Script Plugin** and **Editor Scripting Utilities**, and add `UDIMTool.py` as a startup script in **Project Settings > Plugins > Python**. The importer uses Unreal's Interchange system.

Restart the editor, then run **Tools > UDIM Tools > Open UDIM Builder** and point it at this copy's `UdimCombiner.bat`. The path is remembered in the project's `Saved/Config/Python/UDIMSettings.ini`. If the project was set up for a different copy of the builder, update `UDIMScriptPath` there.

## Usage
Run `UdimCombiner.bat`, or from Unreal use **Tools > UDIM Tools > Open UDIM Builder**.

1. Click **New** to name a set and pick its source and output folders.
2. Check the Color, Normal and ORS thumbnails in their final UDIM positions. Drag a thumbnail onto another tile to move it, and the Color, Normal and ORS maps travel together.
3. Resolve anything the validation panel flags as blocking. Green means ready, amber is a warning, red blocks the build.
4. Generate the selected set.
5. With the matching project open, use the builder's import button, or **Tools > UDIM Tools > Advanced > Import Latest UDIM Build**.

**Advanced > Build and Import ALL UDIMs** does steps 4 and 5 for every set at once.

Each channel takes its required 8- or 16-bit PNG depth from its first tile (UDIM 1001), and a later tile with a different depth blocks the build. Tiles you no longer ship can be marked deprecated, which swaps in the placeholder PNGs from `UdimCombiner/Resources`.

[Artist guide](UdimCombiner/README.md) covers the tile editing, the validation rules and the Perforce behaviour in more detail.

## Tests
Run from this folder:
```
python -B -m unittest discover -s UdimCombiner -p "test_*.py"
```
The Unreal checks run against a mock editor, so confirm imports in your own engine version before rolling the tool out to a team.
