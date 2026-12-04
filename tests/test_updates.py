import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from cocehode.updates import available_update, check_for_update, start_update_notice


class TestUpdates(unittest.TestCase):
    def test_registry_comparison_uses_numeric_version_parts(self):
        for latest, expected in (("1.0.10", "1.0.10"), ("1.0.1", None), ("1.0.0", None)):
            with self.subTest(latest=latest):
                metadata = io.BytesIO(json.dumps({"name": "cocehode", "version": latest}).encode())
                with patch("cocehode.updates.urlopen", return_value=metadata):
                    self.assertEqual(available_update(), expected)

    def test_failed_check_reports_offline_without_a_traceback(self):
        stderr = io.StringIO()
        with patch("cocehode.updates.available_update", side_effect=OSError), redirect_stderr(stderr):
            self.assertEqual(check_for_update(), 1)
        self.assertIn("Gagal memeriksa versi", stderr.getvalue())

    def test_repl_notice_only_reports_a_new_version(self):
        for latest in (None, "1.0.2"):
            with self.subTest(latest=latest):
                stdout = io.StringIO()
                with patch("cocehode.updates.available_update", return_value=latest), \
                     patch("cocehode.updates.Thread") as thread, redirect_stdout(stdout):
                    start_update_notice()
                    thread.call_args.kwargs["target"]()
                if latest:
                    self.assertIn(latest, stdout.getvalue())
                    self.assertIn("cocehode upgrade", stdout.getvalue())
                else:
                    self.assertEqual(stdout.getvalue(), "")
