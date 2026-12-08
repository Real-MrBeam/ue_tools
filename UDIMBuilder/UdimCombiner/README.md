# UDIM Builder artist guide

Run `UdimCombiner.bat` to preview, arrange and generate Color, Normal and ORS UDIM tiles. It installs the UI and Perforce packages if they are missing. The [Unreal setup](../README.md) is optional, and you can generate files without it.

A small example set ships in `Examples/`, and its [guide](Examples/README.md) walks through generating it without a Perforce connection.

## Workflow

1. Pick a texture set on the left. Green means ready, amber is a warning, red stops the build.
2. Check the Color, Normal and ORS thumbnails in their final UDIM positions.
3. Fix anything shown in red.
4. Generate the set.
5. In Unreal, use the builder's import button or `Tools > UDIM Tools > Advanced > Import Latest UDIM Build`.

`Build and Import ALL UDIMs` does steps 4 and 5 for every set. Sets that fail are skipped, and the rest still import.

## Working with tiles

- **New / Edit** set up a set's source and output folders and its Unreal settings, so you never edit a config by hand. For a new set, picking the source folder finds every `T_<name>_C.png`, `_N.png` and `_ORS.png` group, including the ones in subfolders, and adds one tile each.
- **Drag a thumbnail** onto another tile to move it there. Tiles in between shift along, and Color, Normal and ORS move together.
- **Add tile** adds a tile from a PNG you pick. **Add tile by name** adds one before its maps exist, and it stays red until they do.
- **Edit tile** swaps in a different source group. **Remove tile** takes the tile out without deleting any PNGs.
- **Mark deprecated** keeps the tile's UDIM position but builds it from a placeholder.
- **Double-click** a thumbnail to open that PNG in your image editor, or right-click for `Open source folder` and `Open in default app (no checkout)`.
- **Resolution audit** colours each thumbnail by its source resolution and shows its pixel size. It does not read Unreal's maximum size or platform settings.

Use **Refresh** after changing PNGs outside the tool.

Your changes are a draft until you press `Save tile changes`, and `Revert` throws them away. Generating with unsaved changes warns instead of building, and the generated PNGs only change when you press Generate.

`Remove` on the left takes a set out of the list, so builds skip it. Your textures stay where they are, and the set's config is archived rather than deleted, so reconcile that move in Perforce.

## What blocks a build

In each channel, the first tile that is valid and not deprecated sets whether that channel is 8-bit or 16-bit. A later tile at a different depth is named in validation and stops the build.

Source PNGs are copied as they are, so an sRGB tag never stops a build. On import, Color is saved with sRGB on, Normal and ORS with sRGB off.

Deprecated tiles show the original texture with pink stripes in the preview, and build from the placeholder that matches the channel's depth. Keep all six placeholders in `Resources`:

- `T_Deprecated_C.png`, `T_Deprecated_N.png`, `T_Deprecated_ORS.png`
- `T_Deprecated_C_16.png`, `T_Deprecated_N_16.png`, `T_Deprecated_ORS_16.png`

A set that is deprecated all the way through uses the 8-bit placeholders.

## Generating

Generation copies your PNGs without touching the pixels or the metadata. Older tiles in the output folder that match this set's output names are cleaned up after a successful build, and unrelated files are left alone.

If a build fails, the tool puts the previous output back. On the rare occasion it cannot, it keeps the backup and the warning names the folder it is in, so check that folder before you delete it.

## Perforce

The builder syncs your sources before a build and checks out what it needs to change. It never submits or reverts anything, so review and reconcile the generated files in P4V as usual.

**Perforce setup...** checks your server, user name and art workspace. Use the same values as P4V. It can also create or repair that workspace's local Perforce config once the connection works, and it never stores your password.

- **Sources** are synced before generating. Files you have checked out are used as they are. The build stops if another workspace has a source checked out, if it has been changed without a checkout, or if it is not in Perforce.
- **Configs** are checked out when you edit or remove a set. If another workspace has it checked out, the edit is blocked and you are told who has it. A new config is added for you when Perforce is connected, and otherwise you are warned that it still needs adding.
- **Build files** stay local and are never checked out.

Each set has its own config file, so artists can work on different sets at the same time. Opening a source through your image editor checks it out first; `Open in default app (no checkout)` does not, so it is the safe way to just look at one.

Turn sync off only when you want to build from the files you have right now. That does not check them against the server, and Perforce cannot see another artist's unsaved work.

## Moving to another project

Keep this folder together: the scripts, the batch file, the requirements file and `Resources`. Then either start fresh sets, or copy over the configs you want and update their source, output and Unreal destination paths. A config's source and output paths are read relative to the config file itself.

Each project needs its own copy and its own output folders. Keep `Saved/`, `__pycache__/` and the temporary `.*-udim-*` folders out of version control: the build manifest in `Saved/` belongs to your machine and should never be submitted.
