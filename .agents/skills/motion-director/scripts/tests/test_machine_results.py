"""Regression tests for the executor machine-result contract."""
import io
import json
import os
import tempfile
import subprocess
import sys
import unittest
from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import numpy as np

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "review"))
sys.path.insert(0, str(SCRIPTS / "audio"))

import blur_render  # noqa: E402
import clip  # noqa: E402
import doctor  # noqa: E402
import popscan  # noqa: E402
import render_all  # noqa: E402
import smoke_test  # noqa: E402
import verify  # noqa: E402

COMMON = {"status", "command", "artifacts", "errors", "fix"}


class TestMachineResults(unittest.TestCase):
    def test_executor_help_exposes_json_at_machine_boundaries(self):
        for script in [
            SCRIPTS / "doctor.py",
            SCRIPTS / "clip.py",
            SCRIPTS / "render_all.py",
            SCRIPTS / "blur_render.py",
            SCRIPTS / "smoke_test.py",
            SCRIPTS / "review" / "popscan.py",
            SCRIPTS / "audio" / "verify.py",
        ]:
            proc = subprocess.run([sys.executable, str(script), "--help"],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("--json", proc.stdout, str(script))

    def test_doctor_result_carries_common_contract(self):
        result = doctor.machine_result(False, [("project.json", False, "missing")])
        self.assertTrue(COMMON <= set(result))
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["command"], "doctor")
        self.assertIn("HyperFrames doctor", result["errors"])
        self.assertIn("checks", result)

    def test_audio_verify_result_carries_common_contract(self):
        result = verify.machine_result("out/v.mp4", False, [], 12.5)
        self.assertTrue(COMMON <= set(result))
        self.assertEqual(result["command"], "audio/verify")
        self.assertEqual(result["worst_error_ms"], 12.5)
        self.assertEqual(result["errors"], ["one or more effects are outside tolerance"])

    def test_blur_render_result_carries_common_contract(self):
        result = blur_render.machine_result("out/v.mp4", 4, "looks")
        self.assertTrue(COMMON <= set(result))
        self.assertEqual(result["command"], "blur_render")
        self.assertEqual(result["artifacts"], ["out/v.mp4"])

    def test_smoke_test_result_carries_common_contract(self):
        rows = [{"label": "hyperframes-check", "ok": True, "fix": ""},
                {"label": "determinism", "ok": False, "fix": "differs"}]
        result = smoke_test.machine_result(rows, ["out/smoke.png"])
        self.assertTrue(COMMON <= set(result))
        self.assertEqual(result["command"], "smoke_test")
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["artifacts"], [])
        self.assertEqual(result["errors"], ["determinism"])

    def test_clip_result_carries_common_contract(self):
        args = Namespace(scene="hook", quality="draft", format="vertical")
        result = clip.machine_result(args, sounded=True)
        self.assertTrue(COMMON <= set(result))
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["artifacts"], ["out/clips/hook.final.mp4"])

    def test_render_all_result_carries_common_contract(self):
        result = render_all.machine_result(["vertical"], "looks", sounded=False)
        self.assertTrue(COMMON <= set(result))
        self.assertEqual(result["artifacts"], ["out/vertical.mp4"])
        self.assertEqual(result["errors"], [])

    def test_clip_json_stdout_is_single_machine_object(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                Path("project.json").write_text(json.dumps({"formats": ["vertical"], "duration": 5}), encoding="utf-8")
                stdout, stderr = io.StringIO(), io.StringIO()
                argv = ["clip.py", "hook", "--json"]
                with mock.patch.object(sys, "argv", argv),                      mock.patch.object(clip, "render_solo", return_value=False),                      redirect_stdout(stdout), redirect_stderr(stderr):
                    code = clip.main()
            finally:
                os.chdir(old)
        self.assertEqual(code, 0)
        result = json.loads(stdout.getvalue())
        self.assertEqual(result["command"], "clip")
        self.assertEqual(result["artifacts"], ["out/clips/hook.mp4"])

    def test_render_all_json_stdout_is_single_machine_object(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                Path("project.json").write_text(json.dumps({"formats": ["vertical"], "duration": 5}), encoding="utf-8")
                stdout, stderr = io.StringIO(), io.StringIO()
                argv = ["render_all.py", "draft", "--json"]
                with mock.patch.object(sys, "argv", argv),                      mock.patch.object(render_all, "render_and_restore"),                      mock.patch.object(render_all, "has_music", return_value=False),                      mock.patch.object(render_all, "has_cues", return_value=False),                      redirect_stdout(stdout), redirect_stderr(stderr):
                    code = render_all.main()
            finally:
                os.chdir(old)
        self.assertEqual(code, 0)
        result = json.loads(stdout.getvalue())
        self.assertEqual(result["command"], "render_all")
        self.assertEqual(result["artifacts"], ["out/vertical.mp4"])

    def test_popscan_json_is_final_stdout_and_progress_is_stderr(self):
        frames = np.zeros((4, 4, 160), dtype=np.float32)
        argv = ["popscan.py", "out/v.mp4", "--loop", "--json"]
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(popscan, "frames", return_value=(frames, 30.0)), \
             redirect_stdout(stdout), redirect_stderr(stderr), \
             self.assertRaises(SystemExit) as cm:
            popscan.main()
        self.assertEqual(cm.exception.code, 0)
        result = json.loads(stdout.getvalue())
        self.assertTrue(COMMON <= set(result))
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["command"], "popscan")
        self.assertIn("checks", result)
        self.assertIn("no single-frame pops", stderr.getvalue())

    def test_popscan_failure_result_names_pop_artifact(self):
        result = popscan.machine_result("out/v.mp4", 10, [(3, 9.0)], 30.0, True, 2.0)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["artifacts"], ["out/review/pops.png"])
        self.assertEqual(len(result["errors"]), 2)


if __name__ == "__main__":
    unittest.main()
