# UDIM Builder

A standalone Windows tool for preparing Color, Normal and ORS UDIM textures, with an optional Unreal Editor importer. Each project can have its own copy and texture sets.

> Most of this tool's code was written with an AI assistant.

## Setup

1. Install Python 3.10 or newer and make sure `python` is available on PATH.
2. Keep the whole `UdimCombiner` folder together. Run `UdimCombiner.bat`; it installs missing PySide6 and P4Python requirements automatically.
3. For Unreal integration, copy `Python/UDIMTool.py` and `Python/UDIMPipeline.py` into your project's `Content/Python`. Enable Python Editor Script Plugin and Editor Scripting Utilities, and add `UDIMTool.py` to the Python startup scripts in Project Settings. The importer uses Unreal's Interchange system.
4. Restart the editor. Open **Tools > UDIM Tools > Open UDIM Builder** and select this copy's `UdimCombiner.bat` when asked.

The Unreal scripts store their settings in the project's local `Saved/Config/Python/UDIMSettings.ini`. If this project was already configured for another Builder, update its `UDIMScriptPath` to this copy before launching it. Unreal uses external Python and performs the same requirement checks as the standalone launch.

## First texture set

1. Click **New**, name the set and select its source folder. The Builder scans for `T_<name>_C.png`, `T_<name>_N.png` and `T_<name>_ORS.png`.
2. Choose an output folder. Set the Unreal destination and asset names in the separate importer settings.
3. Drag thumbnails to arrange tiles. Add, replace, remove or mark tiles deprecated, then save your changes.
4. Check validation and **Generate selected set**.
5. With the matching Unreal project open, use the Builder's import button, or **Tools > UDIM Tools > Advanced > Import Latest UDIM Build**.

**Advanced > Build and Import ALL UDIMs** builds every configured set and imports the successful ones. Import Latest reads your local build manifest.

The built-in **Resolution audit** button remains in the Builder. No project-specific C++ audit library is required.

## Perforce and sharing

Perforce safety checks are retained. Use **Perforce setup...** for your own server and art workspace. The sync checkbox controls whether generation gets the latest source PNGs; turn it off only when you want to generate from local files. Editing tracked set files still checks Perforce ownership.

Share the tool, its six `Resources` PNGs and your saved `Configs/*.txt` files. Configs contain tile order, deprecated tags, paths and import settings. A new project starts with an empty Configs folder.

Keep `Saved/`, `__pycache__/` and temporary `.*-udim-*/` folders out of version control and distribution. The build manifest stays local. Use separate Builder copies and output folders for independent projects.

[Artist guide](UdimCombiner/README.md)

## Tests

From the package's root folder:

```text
python -B -m unittest discover -s UdimCombiner -p "test_*.py"
```

The automated Unreal checks use a mock editor; verify imports in your project's Unreal version before team rollout.
