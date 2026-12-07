"""Tests for check_output.py and reset_demo.py, run in a temporary copy of the demo.
Expected answers were worked out by hand (see the top of check_output.py)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOOD = "branch,receipts,total_rm\nbranch-ampang,3,174.40\nbranch-cheras,2,250.00\nbranch-klang,4,1612.30\nTOTAL,9,2036.70\n"


class CheckOutputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for name in ("check_output.py", "reset_demo.py"):
            shutil.copy(ROOT / name, self.tmp / name)
        shutil.copytree(ROOT / "demo" / "original", self.tmp / "demo" / "original")
        self.run_py("reset_demo.py")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_py(self, script):
        return subprocess.run([sys.executable, script], cwd=self.tmp, capture_output=True, text=True)

    def finish_flow(self, summary):
        """Do by hand what the flow does: write the summary and move the files to done."""
        (self.tmp / "demo" / "out" / "summary.csv").write_text(summary, encoding="utf-8-sig")
        for f in (self.tmp / "demo" / "inbox").glob("*.csv"):
            f.rename(self.tmp / "demo" / "done" / f.name)

    def test_reset_puts_three_files_in_inbox(self):
        self.assertEqual(sorted(p.name for p in (self.tmp / "demo" / "inbox").iterdir()),
                         ["branch-ampang.csv", "branch-cheras.csv", "branch-klang.csv"])
        self.assertEqual(list((self.tmp / "demo" / "out").iterdir()), [])

    def test_correct_output_passes(self):
        self.finish_flow(GOOD)
        r = self.run_py("check_output.py")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS", r.stdout)

    def test_output_from_the_real_power_automate_run_passes(self):
        self.finish_flow((ROOT / "screenshots" / "summary-from-real-run.csv").read_text(encoding="utf-8-sig"))
        self.assertEqual(self.run_py("check_output.py").returncode, 0)

    def test_number_without_trailing_zero_passes(self):
        self.finish_flow(GOOD.replace("174.40", "174.4").replace("250.00", "250"))
        self.assertEqual(self.run_py("check_output.py").returncode, 0)

    def test_wrong_total_fails(self):
        self.finish_flow(GOOD.replace("TOTAL,9,2036.70", "TOTAL,9,2036.69"))
        r = self.run_py("check_output.py")
        self.assertEqual(r.returncode, 1)
        self.assertIn("TOTAL", r.stdout)

    def test_missing_branch_fails(self):
        self.finish_flow(GOOD.replace("branch-cheras,2,250.00\n", ""))
        self.assertEqual(self.run_py("check_output.py").returncode, 1)

    def test_file_left_in_inbox_fails(self):
        self.finish_flow(GOOD)
        (self.tmp / "demo" / "done" / "branch-klang.csv").rename(self.tmp / "demo" / "inbox" / "branch-klang.csv")
        r = self.run_py("check_output.py")
        self.assertEqual(r.returncode, 1)
        self.assertIn("inbox", r.stdout)

    def test_no_summary_fails(self):
        self.assertNotEqual(self.run_py("check_output.py").returncode, 0)


class FlowFileTests(unittest.TestCase):
    def test_flow_has_the_expected_actions(self):
        text = (ROOT / "flow" / "daily-sales-merge.txt").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("SET Root TO"))
        for action in ("Folder.GetFiles", "File.ReadFromCSVFile.ReadCSV", "Text.ToNumber", "File.WriteText", "File.Move"):
            self.assertIn(action, text)
        self.assertEqual(text.count("LOOP FOREACH"), sum(l.strip() == "END" for l in text.splitlines()))


if __name__ == "__main__":
    unittest.main()
