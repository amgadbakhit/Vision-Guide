import unittest
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from config import ROOT, Options
from interface.controls import NAV_PAGES
from interface.benchmarks import local_rows
from interface import results
from pipeline import build_mock_pipeline
import numpy as np


class Pages(unittest.TestCase):
    def test_navigation_and_model_persistence(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        self.assertFalse(app.exception)
        app.radio(key="vg_page").set_value("Model Configuration").run()
        model = app.selectbox(key="vg_detection_model")
        self.assertEqual(model.value, "yolo11n")
        self.assertEqual(len(model.options), 4)
        model.set_value("fasterrcnn").run()
        for language in ("English", "العربية"):
            app.radio(key="vg_language_label").set_value(language).run()
            for page in NAV_PAGES:
                app.radio(key="vg_page").set_value(page).run()
                self.assertFalse(app.exception, page)
                self.assertEqual(
                    app.session_state["_vg_persisted_cfg"]["vg_detection_model"], "fasterrcnn"
                )
        app.radio(key="vg_page").set_value("Model Configuration").run()
        app.radio(key="vg_provider_mode").set_value("Demo / Mock Mode").run()
        self.assertTrue(app.warning)
        self.assertFalse(app.exception)

    def test_visible_speech_only(self):
        result = build_mock_pipeline().process_frame(np.zeros((120, 240, 3), dtype=np.uint8))
        result.data_source = "REAL MODELS"
        with patch.object(results, "st") as page, patch.object(
            results, "speak"
        ) as speak, patch.object(results, "heading"), patch.object(
            results, "language", return_value="en"
        ):
            results.guidance(result)
            import re, html

            visible = re.findall(r"<li>(.*?)</li>", page.html.call_args.args[0])
            self.assertTrue(visible)
            speak.assert_called_once_with("\n".join(map(html.unescape, visible)), scene=True)

    def test_local_report(self):
        self.assertEqual(len(list(local_rows())), 3)

    def test_camera_frame_and_stop(self):
        from interface import live_camera

        class State(dict):
            __getattr__ = dict.__getitem__
            __setattr__ = dict.__setitem__

        state = State()
        state.vg_camera = {
            "frame": {
                "stream": "test",
                "id": 1,
                "jpeg": live_camera._jpeg(np.zeros((120, 240, 3), dtype=np.uint8)),
            }
        }
        options = Options(mock=True, tracker="sort", depth="midas_small")
        with patch.object(live_camera.st, "session_state", state):
            live_camera._receive(options)
            self.assertTrue(state._reply["image"])
            self.assertTrue(state._reply["depth"])
            self.assertTrue(state._reply["text"])
            state.vg_camera = {"frame": {"stop": True}}
            live_camera._receive(options)
            self.assertNotIn("_live", state)
            self.assertNotIn("_reply", state)

    def test_photo_download_and_speech_controls(self):
        # Exercise rendering using a fixture and the real result view.
        app = AppTest.from_string("""
import streamlit as st
import numpy as np
from interface.results import photo_result
from pipeline import build_mock_pipeline
frame = np.zeros((180,320,3),dtype=np.uint8)
result=build_mock_pipeline().process_frame(frame)
result.data_source="REAL MODELS"
photo_result(frame,result)
""").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.get("download_button")), 1)
        self.assertTrue(
            any("Read Scene Guidance" in str(el.proto) for el in app if hasattr(el, "proto"))
        )

    def test_compare_visits_all_detectors(self):
        from config import DETECTORS
        from interface.runtime import compare

        with patch("interface.runtime.Session") as session:
            output = compare(None, Options(), lambda *_: None)
            self.assertEqual(list(output), list(DETECTORS))
            self.assertEqual([c.args[0].model for c in session.call_args_list], list(DETECTORS))
            self.assertEqual(session.return_value.run.call_count, 8)
