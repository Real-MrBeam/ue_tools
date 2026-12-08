import importlib
import json
import os
import re
import time
import uuid
from pathlib import Path

import unreal


MENU_NAME = "LevelEditor.MainMenu.Tools"
SECTION_NAME = "UDIMToolsSection"
SUBMENU_NAME = "UDIMTools"
UDIM_ENTRY_NAMES = (
    "OpenUDIMBuilder",
    "BuildAndImportUDIMs",
    "ImportLatestUDIMs",
    "ImportLatestSelectedUDIMs",
    "AuditUDIMResolutions",
    "LaunchEUW_UDIM",
)

_IMPORT_BRIDGE_ID = uuid.uuid4().hex
_IMPORT_BRIDGE_POLL_AT = 0.0
_IMPORT_BRIDGE_HEARTBEAT_AT = 0.0


def _write_bridge_json(path, payload):
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        temporary.write_text(json.dumps(payload) + "\n", encoding="utf-8")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _import_bridge_root():
    import UDIMPipeline

    configured = UDIMPipeline._get_setting(UDIMPipeline.SCRIPT_PATH_KEY)
    tool_path = Path(configured).expanduser() if configured else None
    return tool_path.parent / "Saved" if tool_path and tool_path.is_file() else None


def _import_bridge_tick(_delta_seconds):
    global _IMPORT_BRIDGE_POLL_AT, _IMPORT_BRIDGE_HEARTBEAT_AT
    clock = time.monotonic()
    if clock - _IMPORT_BRIDGE_POLL_AT < 0.25:
        return
    _IMPORT_BRIDGE_POLL_AT = clock
    try:
        saved_dir = _import_bridge_root()
        if saved_dir is None:
            return
        saved_dir.mkdir(parents=True, exist_ok=True)
        if clock - _IMPORT_BRIDGE_HEARTBEAT_AT >= 1.0:
            project_dir = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve()
            _write_bridge_json(saved_dir / f"UDIMImportBridge.{_IMPORT_BRIDGE_ID}.json", {
                "instance_id": _IMPORT_BRIDGE_ID,
                "project_dir": str(project_dir),
                "pid": os.getpid(),
                "seen_at": time.time(),
            })
            _IMPORT_BRIDGE_HEARTBEAT_AT = clock

        request_path = saved_dir / f"UDIMImportRequest.{_IMPORT_BRIDGE_ID}.json"
        if not request_path.is_file():
            return
        claimed_path = saved_dir / f".{request_path.name}.{uuid.uuid4().hex}.processing"
        try:
            request_path.replace(claimed_path)
        except FileNotFoundError:
            return
        request_id = None
        success = False
        detail = ""
        try:
            request = json.loads(claimed_path.read_text(encoding="utf-8"))
            request_id = request.get("request_id")
            if not isinstance(request_id, str) or not re.fullmatch(r"[0-9a-f]{32}", request_id):
                raise ValueError("Invalid UDIM import request ID.")
            if request.get("action") != "import_latest_manifest":
                raise ValueError("Unknown UDIM import request.")
            import UDIMPipeline

            importlib.reload(UDIMPipeline)
            success = bool(UDIMPipeline.import_latest_manifest())
            if not success:
                detail = "Unreal Editor could not import the latest UDIM build. See its import dialog and Output Log."
        except Exception as exc:
            detail = f"Unreal Editor could not import the latest UDIM build: {exc}"
            unreal.log_error(detail)
        finally:
            claimed_path.unlink(missing_ok=True)
            if request_id and re.fullmatch(r"[0-9a-f]{32}", request_id):
                _write_bridge_json(saved_dir / f"UDIMImportResult.{request_id}.json", {
                    "request_id": request_id,
                    "success": success,
                    "message": detail,
                })
    except Exception as exc:
        unreal.log_error(f"UDIM import bridge failed: {exc}")


def _pipeline_command(function_name):
    return (
        "import importlib\n"
        "import UDIMPipeline\n"
        "importlib.reload(UDIMPipeline)\n"
        f"UDIMPipeline.{function_name}()\n"
    )


def _add_python_entry(menu, name, label, tooltip, command, insert_name="", insert_type=None):
    if insert_type is None:
        insert_type = unreal.ToolMenuInsertType.DEFAULT
    entry = unreal.ToolMenuEntry(
        name=name,
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert(insert_name, insert_type),
    )
    entry.set_label(label)
    entry.set_tool_tip(tooltip)
    entry.set_string_command(
        type=unreal.ToolMenuStringCommandType.PYTHON,
        custom_type=unreal.Name(""),
        string=command,
    )
    menu.add_menu_entry("", entry)


def register_udim_tool():
    tool_menus = unreal.ToolMenus.get()
    menu = tool_menus.extend_menu(MENU_NAME)
    menu.add_section(SECTION_NAME, label=unreal.Text("Texture Tools"))
    for entry_name in UDIM_ENTRY_NAMES:
        tool_menus.remove_entry(MENU_NAME, SECTION_NAME, entry_name)

    submenu = menu.add_sub_menu(
        owner=menu.menu_name,
        section_name=SECTION_NAME,
        name=SUBMENU_NAME,
        label="UDIM Tools",
        tool_tip="Build and import UDIM textures.",
    )
    for entry_name in UDIM_ENTRY_NAMES:
        tool_menus.remove_entry(submenu.menu_name, "", entry_name)
    tool_menus.remove_entry(submenu.menu_name, "", "Advanced")

    _add_python_entry(
        submenu,
        "OpenUDIMBuilder",
        "Open UDIM Builder",
        "Preview, validate and generate UDIM source tiles.",
        _pipeline_command("open_builder"),
        insert_type=unreal.ToolMenuInsertType.FIRST,
    )
    advanced = submenu.add_sub_menu(
        owner=menu.menu_name,
        section_name="",
        name="Advanced",
        label="Advanced",
        tool_tip="Batch building and importing existing UDIM builds.",
    )
    for entry_name in UDIM_ENTRY_NAMES:
        tool_menus.remove_entry(advanced.menu_name, "", entry_name)
    _add_python_entry(
        advanced,
        "BuildAndImportUDIMs",
        "Build and Import ALL UDIMs",
        "Sync and validate sources for all configured UDIM sets, generate them, then import successful sets.",
        _pipeline_command("build_and_import"),
        insert_type=unreal.ToolMenuInsertType.FIRST,
    )
    _add_python_entry(
        advanced,
        "ImportLatestUDIMs",
        "Import Latest UDIM Build",
        "Import the most recent successful UDIM manifest without rebuilding source tiles.",
        _pipeline_command("import_latest_manifest"),
        insert_name="BuildAndImportUDIMs",
        insert_type=unreal.ToolMenuInsertType.AFTER,
    )
    tool_menus.refresh_all_widgets()


register_udim_tool()

_previous_bridge_handle = globals().get("_IMPORT_BRIDGE_HANDLE")
if _previous_bridge_handle is not None:
    unreal.unregister_slate_post_tick_callback(_previous_bridge_handle)
_IMPORT_BRIDGE_HANDLE = unreal.register_slate_post_tick_callback(_import_bridge_tick)
