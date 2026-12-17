import contextlib
import io
import json
import os
import runpy
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts/wait-reports"
FIXTURES = ROOT / "fixtures/wait-reports"
MAIN = runpy.run_path(str(SCRIPT))["main"]


def run(*args):
    argv = [str(SCRIPT), "--quiet", *args]
    stdout, stderr = io.StringIO(), io.StringIO()
    code = 0
    with patch.object(sys, "argv", argv), contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        try:
            MAIN()
        except SystemExit as error:
            code = error.code
    return SimpleNamespace(returncode=code, stdout=stdout.getvalue(), stderr=stderr.getvalue())


def fixture(case, *extra):
    return run("--glob", "reports/*.md", "--fixture", str(FIXTURES / f"{case}.json"), *extra)


class WaitReportsTests(unittest.TestCase):
    def test_new_file(self):
        result = fixture("new_file")
        output = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(output["event"], "report")
        self.assertEqual(output["detail"], {"files": ["reports/b.md"], "new": ["reports/b.md"]})
        self.assertEqual(output["elapsed_s"], 60)

    def test_changed_file(self):
        result = fixture("changed_file")
        output = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(output["detail"], {"files": ["reports/a.md"], "new": []})

    def test_timeout_is_the_heartbeat(self):
        result = fixture("quiet", "--timeout", "90")
        output = json.loads(result.stdout)
        self.assertEqual(result.returncode, 3)
        self.assertEqual(output["event"], "timeout")
        self.assertEqual(output["elapsed_s"], 90)

    def test_real_files_present_before_the_wait_do_not_fire(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "old-report.md").write_text("old")
            result = run("--glob", os.path.join(folder, "*-report.md"), "--timeout", "0.2", "--interval", "0.1")
            self.assertEqual(result.returncode, 3)

    def test_real_new_file_fires(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder, "new-report.md")

            def late_sleep(seconds, real_sleep=time.sleep):
                target.write_text("done")
                real_sleep(seconds)

            with patch("time.sleep", late_sleep):
                result = run("--glob", os.path.join(folder, "*-report.md"), "--timeout", "5", "--interval", "0.05")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["detail"]["new"], [str(target)])


if __name__ == "__main__":
    unittest.main()
