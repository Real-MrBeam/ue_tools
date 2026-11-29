# Memreport Viewer - Texture Pool
### UE 5

A viewer for Unreal Engine `memreport -full` captures. It finds every memreport in a folder, charts how much texture memory each one used, and lets you step between them to see which textures came in, dropped out, grew or shrank.

Use it to answer "why did the texture pool grow?" without reading memreport text files by hand.

![image](../readme/poolview.gif)

> Most of this tool's code was written with an AI assistant. If that is something you would rather avoid, this is your heads-up before you use it.

## Requirements
- Python 3.10 or newer, with tkinter. The python.org Windows installer includes tkinter by default.
- No other packages.

## Install
Copy `poolview.bat`, `poolview.py` and `pooldump.py` into `<YourProject>/Content/Python/memreportViewer`. Keep the three files together.

From there it finds your project's `Saved/Profiling/MemReports` folder on its own. Any folder three levels below the project root works, and you can always point it somewhere else.

## Capturing memreports
1. Run your game, or play in editor.
2. Open the console and run `memreport -full`.
3. The report lands in `Saved/Profiling/MemReports`.

Take one capture before and one after the change you want to measure.

## Usage
Double-click `poolview.bat`. It opens the viewer on your project's `Saved/Profiling/MemReports` folder.

To view a different folder, click **Open folder…** in the viewer, or pass the folder on the command line:
```
python poolview.py D:\MyProject\Saved\Profiling\MemReports
```
