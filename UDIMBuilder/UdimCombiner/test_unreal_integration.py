"""Portable menu and build/import handoff, without a running Unreal editor."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import udim_core
from test_udim_core import write_config, write_texture


PYTHON_DIR = Path(__file__).resolve().parents[1] / "Python"


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, PYTHON_DIR / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class UnrealIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.unreal = MagicMock()
        self.unreal.Paths.project_dir.return_value = str(self.root / "ExampleProject")
        self.unreal.Paths.convert_relative_path_to_full.side_effect = lambda value: value
        self.entries = []

        def entry(**kwargs):
            item = MagicMock()
            self.entries.append(item)
            return item

        self.unreal.ToolMenuEntry.side_effect = entry
        modules = patch.dict(sys.modules, {"unreal": self.unreal})
        modules.start()
        self.addCleanup(modules.stop)
        self.pipeline = load_script("UDIMPipeline")
        pipeline_module = patch.dict(sys.modules, {"UDIMPipeline": self.pipeline})
        pipeline_module.start()
        self.addCleanup(pipeline_module.stop)
        self.menu = load_script("UDIMTool")

    def test_portable_menu_has_builder_and_advanced_batch_actions(self):
        labels = [entry.set_label.call_args.args[0] for entry in self.entries]
        self.assertEqual(labels, [
            "Open UDIM Builder", "Build and Import ALL UDIMs", "Import Latest UDIM Build",
        ])
        main_menu = self.unreal.ToolMenus.get.return_value.extend_menu.return_value
        submenu = main_menu.add_sub_menu.return_value
        self.assertEqual(submenu.add_menu_entry.call_count, 1)
        self.assertEqual(submenu.add_sub_menu.call_args.kwargs["label"], "Advanced")
        self.assertEqual(submenu.add_sub_menu.return_value.add_menu_entry.call_count, 2)

    def test_builder_request_imports_three_channel_build_and_reports_success(self):
        config = write_config(self.root, ["Leaf"])
        write_texture(self.root, "Leaf")
        saved = self.root / "Saved"
        results, manifest = udim_core.run_configs(
            [config], sync=False, manifest_path=saved / "UDIMBuildManifest.json",
        )
        self.assertTrue(results[0].success)
        with patch.object(self.menu, "_import_bridge_root", return_value=saved), \
                patch.object(self.menu.time, "monotonic", return_value=100.0):
            self.menu._import_bridge_tick(0.0)
        project = self.root / "ExampleProject"
        listeners = udim_core.find_unreal_import_listeners(saved, project)
        self.assertEqual(len(listeners), 1)
        request_id = udim_core.queue_unreal_import(saved, listeners[0])

        with patch.object(self.menu, "_import_bridge_root", return_value=saved), \
                patch.object(self.menu.time, "monotonic", return_value=102.0), \
                patch.object(self.menu.importlib, "reload", return_value=self.pipeline), \
                patch.object(self.pipeline, "_latest_manifest_path", return_value=manifest), \
                patch.object(self.pipeline, "_import_asset", return_value=(True, "created")) as importer, \
                patch.object(self.pipeline, "_ensure_channel_srgb", return_value=None) as srgb:
            self.menu._import_bridge_tick(0.0)

        reply = json.loads((saved / ("UDIMImportResult." + request_id + ".json")).read_text())
        self.assertTrue(reply["success"], reply["message"])
        self.assertEqual(importer.call_count, 3)
        self.assertEqual({call.args[1] for call in srgb.call_args_list}, {"C", "N", "ORS"})
        self.assertTrue(all(call.args[-1].is_file() for call in importer.call_args_list))
        self.assertFalse(list(saved.glob("UDIMImportRequest.*.json")))


if __name__ == "__main__":
    unittest.main()
