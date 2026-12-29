"""从独立工作目录运行两个 CLI，只检查进程结果和公开产物。"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)

    def invoke(self, script, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-B", ROOT / script, *args], cwd=self.work,
            capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        return result

    def test_shipping_evidence(self):
        for case, code, verdict, before, after in [
            ("fixed", 0, "支持", [5, 5, 0], [5, 0, 0]),
            ("fake", 1, "反驳", [5, 5, 0], [0, 0, 0]),
            ("inconclusive", 2, "证据不足", [5, 0, 0], [5, 0, 0]),
        ]:
            with self.subTest(case=case):
                self.invoke("examples/demo.py", "--case", case, "--out", case, code=code)
                data = json.loads((self.work / case / "evidence.json").read_bytes())
                self.assertEqual((data["exit_code"], data["verdict"]), (code, verdict))
                for role, fees in [("baseline", before), ("candidate", after)]:
                    rows = data[role]
                    self.assertEqual([r["amount"] for r in rows], [99, 100, 101])
                    self.assertEqual([r["expected"] for r in rows], [5, 0, 0])
                    self.assertEqual([r["actual"] for r in rows], fees)
                    self.assertEqual([r["exit_code"] for r in rows], [0, 0, 0])

    def test_existing_evidence_is_untouched(self):
        path = self.work / "evidence.json"
        path.write_bytes(b"original")
        self.invoke("examples/demo.py", "--case", "fixed", "--out", ".", code=2)
        self.assertEqual(path.read_bytes(), b"original")

    def paired(self, rows, target, code=0):
        path = self.work / "pairs.csv"
        path.write_text("unit,before,after\n" + rows, encoding="utf-8")
        return self.invoke("scripts/paired.py", path, "--min-pct", str(target), code=code)

    def test_paired_interval_and_thresholds(self):
        # 9 个独立单位，降幅依次排序后为 8% 到 16%，区间取第 2 和第 8 项。
        rows = "".join(f"u{i},{100*i},{(100-g)*i}\n"
                       for i, g in enumerate([12, 9, 15, 11, 8, 10, 16, 14, 13], 1))
        for target, verdict in [(9, "支持"), (12, "证据不足"), (15, "证据不足"), (16, "反驳")]:
            with self.subTest(target=target):
                data = json.loads(self.paired(rows, target).stdout)
                self.assertEqual(data["units"], 9)
                self.assertEqual(data["median_paired_reduction_pct"], 12)
                self.assertEqual(data["median_ci95_pct"], [9, 15])
                self.assertEqual(data["metric_verdict"], verdict)

    def test_minimum_sample_and_decimal_boundary(self):
        rows = "".join(f"u{i},0.3,0.27\n" for i in range(5))
        small = json.loads(self.paired(rows, 10).stdout)
        self.assertIsNone(small["median_ci95_pct"])
        self.assertEqual(small["metric_verdict"], "证据不足")
        six = json.loads(self.paired(rows + "u5,0.3,0.27\n", 10).stdout)
        self.assertEqual(six["median_ci95_pct"], [10, 10])
        self.assertEqual(six["metric_verdict"], "支持")

    def test_invalid_inputs(self):
        for rows, target in [
            ("", 10), ("A,1,2\n A ,3,4", 10), (",2,1", 10), ("A,1", 10),
            ("A,0,1", 10), ("A,2,-1", 10), ("A,NaN,2", 10), ("A,2,inf", 10),
            ("A,2,1", -1), ("A,2,1", 101), ("A,2,1", "NaN"),
        ]:
            with self.subTest(rows=rows, target=target):
                result = self.paired(rows, target, code=2)
                self.assertFalse(result.stdout)
                self.assertNotIn("Traceback", result.stderr)
