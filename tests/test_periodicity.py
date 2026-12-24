"""Offline checks. Run with python -m unittest discover -s tests -v."""

import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from demo.periodicity import read_events, summarize

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "demo" / "periodicity.py"
HEADER = "second,src_ip,dst_ip,dst_port\n"


def rows(times, source="192.0.2.10", destination="198.51.100.10"):
    return "".join(f"{second},{source},{destination},443\n" for second in times)


def results(data):
    return list(summarize(read_events(io.StringIO(HEADER + data))))


class TimingTests(unittest.TestCase):
    def test_documented_output_from_another_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            run = subprocess.run([sys.executable, str(SCRIPT)], cwd=folder,
                                 capture_output=True, text=True, check=True)
        expected = (ROOT / "demo" / "expected.txt").read_text(encoding="utf-8")
        self.assertEqual(run.stdout.splitlines(), expected.splitlines())
        self.assertEqual(run.stderr, "")

    def test_readme_matches_fixture(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        expected = (ROOT / "demo" / "expected.txt").read_text(encoding="utf-8")
        self.assertIn("```text\n" + expected.rstrip() + "\n```", readme)

    def test_four_events_versus_five(self):
        self.assertTrue(results(rows([0, 1, 2, 3]))[0].endswith("INSUFFICIENT_EVENTS"))
        self.assertTrue(results(rows([0, 1, 2, 3, 4]))[0].endswith(" REVIEW"))

    def test_time_order(self):
        self.assertEqual(results(rows([599, 589, 579, 569, 559])),
                         results(rows([559, 569, 579, 589, 599])))

    def test_distinct_hosts_do_not_pool_events(self):
        data = rows([0, 10, 20]) + rows([30, 40], source="192.0.2.11")
        data += rows([30, 40], destination="198.51.100.11")
        self.assertEqual([line.split()[-1] for line in results(data)],
                         ["INSUFFICIENT_EVENTS"] * 3)

    def test_threshold_is_strict(self):
        # Intervals of 85, 115, 85, 115 have mean 100 and population SD 15.
        self.assertTrue(results(rows([0, 85, 200, 285, 400]))[0].endswith(" BELOW_THRESHOLD"))
        self.assertTrue(results(rows([0, 86, 200, 286, 400]))[0].endswith(" REVIEW"))

    def test_zero_span(self):
        self.assertTrue(results(rows([5] * 5))[0].endswith("INSUFFICIENT_TIME_RESOLUTION"))

    def test_bad_inputs(self):
        for data in ["", HEADER, HEADER + rows([-1]), HEADER + rows([600]),
                     HEADER + rows([3]).replace(",443", ",80"),
                     HEADER + "4,192.0.2.1,invalid,443\n",
                     HEADER + "1,192.0.2.1\n", HEADER + rows([1]).strip() + ",extra"]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                read_events(io.StringIO(data))

    def test_invalid_row_prevents_partial_output(self):
        with tempfile.TemporaryDirectory() as folder:
            sample = Path(folder) / "invalid.csv"
            sample.write_text(HEADER + rows([0, 1, 2, 3, 4, 600]), encoding="utf-8")
            run = subprocess.run([sys.executable, str(SCRIPT), str(sample)],
                                 capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, "")
        self.assertIn("line 7", run.stderr)
