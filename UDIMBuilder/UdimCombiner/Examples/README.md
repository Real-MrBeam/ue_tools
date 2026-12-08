# Try the example set

This tiny set contains three patterned tiles, each with Color, Normal and ORS maps. All nine PNGs are 256 x 256 and 8-bit.

1. Open the Builder and select **Example** in the left list.
2. Turn off **Update source PNGs from Perforce when generating** for this local demo. The sample PNGs are not in your Perforce workspace yet.
3. Switch between **Color**, **N** and **ORS**, or try **Resolution audit**.
4. Click **Generate selected set**. This creates nine UDIM files in the Generated folder shown below.
5. To try the Unreal importer, open your test project with the included integration installed. Import this build into **/Game/UDIMExamples**.

You can generate and preview this example without setting up a Perforce connection. Set editing and source editing still use the Builder's existing Perforce checks.

## Folder layout

```text
UdimCombiner/
  Configs/
    ExampleTextures.txt          Set paths, tile order and Unreal settings
  Examples/
    README.md                    This guide
    SourceTextures/
      Checker/
        T_Checker_C.png           Color
        T_Checker_N.png           Normal
        T_Checker_ORS.png         Packed channels
      Stripes/
        T_Stripes_C.png
        T_Stripes_N.png
        T_Stripes_ORS.png
      Dots/
        T_Dots_C.png
        T_Dots_N.png
        T_Dots_ORS.png
    Generated/                   Created when you generate
      UDIM_Example/
        T_Example_C.1001.png
        T_Example_N.1001.png
        T_Example_ORS.1001.png
        ...                      Also 1002 and 1003
```

The source folder is scanned recursively, so each texture can have its own subfolder. Names must match across its C, N and ORS maps. Source names identify textures; the saved tile order determines their UDIM numbers.

| Tile | Texture | Color output |
| --- | --- | --- |
| 1001 | Checker | T_Example_C.1001.png |
| 1002 | Stripes | T_Example_C.1002.png |
| 1003 | Dots | T_Example_C.1003.png |

These are simple test patterns, not finished materials. Normal maps are flat, and the ORS maps are demonstration values. No material or mesh setup is included.

## Your own sets

Click **New**, choose your source folder and a separate output folder, then set the Unreal destination. The UI creates another file in Configs; you do not need to edit the text manually.

Paths in ExampleTextures.txt are relative to Configs, so this example works when the whole tool folder is moved. Keep source files separate from generated output.

When finished, select **Example** and use **Remove** to archive its config, so batch builds no longer include it. If the demo is still untracked and Perforce setup prevents this, close the Builder and move Configs/ExampleTextures.txt to Configs/Unused manually. Keep Examples for reference or remove it afterwards.
