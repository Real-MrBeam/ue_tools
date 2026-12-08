# UDIM Builder artist guide

Run `UdimCombiner.bat` to preview, arrange and generate Color, Normal and ORS UDIM tiles. Missing UI and Perforce requirements install automatically. [Unreal setup](../README.md) is optional for building files.

## Sets and tiles

- **New / Edit:** choose the source and output folders. A new source folder is scanned recursively for `T_<name>_C.png`, `_N.png` and `_ORS.png` groups.
- **Unreal settings:** destination and asset names are used by the importer. They do not change output filenames. Browse selects a folder inside your project's Content directory.
- **Drag thumbnails:** move a tile to another UDIM position. Its three maps move together.
- **Add tile:** browse from the source folder and select any of its three maps. **Add tile by name** creates an entry before the PNGs exist.
- **Edit tile / Remove tile:** replace the selected source group or remove it from this set. Original PNGs are kept.
- **Save tile changes:** saves the order and tags to the set's config. Generate warns if changes are unsaved. **Revert** discards the draft.
- **Remove** in the set list archives an internal config under `Configs/Unused`. Reconcile that move in Perforce.

Thumbnails preload in the background. Use **Refresh** after changing PNGs externally. Double-click to open the source in your chosen image editor; right-click also offers **Open source folder**, viewing in the default app and changing the editor.

## Validation and deprecated tiles

Green sets are ready, amber sets have warnings and red sets have blocking errors. Each channel uses its first valid, non-deprecated tile as the 8- or 16-bit reference. A mismatched tile is named in validation and blocks generation.

**Resolution audit** colors thumbnails by their source resolution and shows dimensions. It does not read Unreal's maximum-size or platform settings.

Mark an unused tile **deprecated** to preserve its UDIM position. The preview retains the original texture with pink stripes; generation substitutes that channel's placeholder. Keep all six PNGs in Resources:

- `T_Deprecated_C.png`, `T_Deprecated_N.png`, `T_Deprecated_ORS.png`
- `T_Deprecated_C_16.png`, `T_Deprecated_N_16.png`, `T_Deprecated_ORS_16.png`

The placeholder matches the reference depth for each channel. An entirely deprecated set uses 8-bit placeholders.

## Generate and import

Generation copies PNGs without altering source pixels or metadata. After a successful build, leftover generated tiles matching this set's output names are deleted automatically. Unrelated files are kept. Cleanup failures are reported without hiding a successful build.

The tool stages changes and rollback backups in temporary `.<set>-udim-*` folders beside the output directory. Read-only backups are cleaned up automatically. If rollback cannot restore an output, its backup is preserved and the warning names the folder; inspect and restore it before deleting that folder.

With Unreal integration installed, open the matching project and use the Builder's import button. The menu also provides **Advanced > Import Latest UDIM Build** and **Advanced > Build and Import ALL UDIMs**. Color imports with sRGB enabled; Normal and ORS use sRGB disabled.

## Working with Perforce

**Perforce setup...** verifies your server, username and art workspace. Use the same values as P4V. The Builder can create or repair the workspace's local Perforce configuration after verifying the connection; it does not store passwords.

When source sync is enabled, your current workspace's checkouts remain untouched and are used for generation. Another workspace's checkout, untracked source or local edits outside Perforce stop the sync and identify the problem. Turning sync off builds current local sources.

Editing a tracked set checks it out and blocks changes if another workspace owns it. New configs are opened for add as exclusive text (`text+l`) when Perforce is connected; otherwise the tool warns that they still need adding. Different sets have separate files so artists can work independently. Source editing through the configured image editor also checks ownership. Viewing through the default app bypasses checkout protection.

Nothing is submitted automatically. Review and reconcile generated outputs in P4V as part of your normal workflow.

## Moving to another project

Keep this folder's scripts, batch files, requirements file and Resources together. Create fresh sets or copy only the configs you need, then update their paths and Unreal destinations. Relative source/output paths are relative to the config file in `Configs`.

Tile order and deprecated tags are shared through `Configs/*.txt`. The current manifest at `Saved/UDIMBuildManifest.json` belongs to your local build and must not be submitted. Exclude Saved, Python caches and temporary staging folders from your package and ignore them in your workspace.

## Command line

```text
python UdimCombiner.py --ui
python UdimCombiner.py --config ExampleTextures.txt
python UdimCombiner.py --config ExampleTextures.txt --no-sync
```

Without a config argument, the command builds all active configs. Bare config filenames are looked up in Configs. Headless local generation with `--no-sync` uses only Python's standard library.
