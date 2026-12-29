#!/usr/bin/env python3
"""运费 CLI 实证演练，仅判断下面三组样例中的修复主张，并非通用语义判定器。

在技能目录运行 python3 examples/demo.py --case fixed --out run-fixed
退出码 0 支持，1 反驳，2 证据不足。每次使用新目录。
"""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
# 独立按规格列出预期值，避免复用被测程序的判断式。
SPEC = {99: 5, 100: 0, 101: 0}
CASES = {
    "fixed": ("old", "fixed"),
    "fake": ("old", "fake"),
    "inconclusive": ("fixed", "fixed"),
}


def observe(version, amount):
    args = ["-I", "shipping.py", version, str(amount)]
    record = {"command": ["python3", *args], "amount": amount, "expected": SPEC[amount]}
    try:
        run = subprocess.run([sys.executable, *args], cwd=HERE, capture_output=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired) as error:
        return dict(record, error=type(error).__name__, actual=None)
    # 只保留短数字输出和错误标记，避免记录环境路径或原始异常信息。
    raw = run.stdout.strip()
    valid = run.returncode == 0 and not run.stderr and raw.isdigit() and len(raw) <= 6
    return dict(record, exit_code=run.returncode, stderr_present=bool(run.stderr),
                actual=int(raw) if valid else None)


def assess(baseline, candidate):
    for rows in (baseline, candidate):
        if [row["amount"] for row in rows] != [99, 100, 101]:
            return 2, "缺少所需用例或用例重复。"
    failures = [str(r["amount"]) for r in candidate
                if r["actual"] is not None and r["actual"] != r["expected"]]
    if failures:
        return 1, "候选版本不符合规格的订单金额（元）为 " + "、".join(failures)
    if any(row["actual"] is None for row in baseline + candidate):
        return 2, "至少一次执行未取得有效运费。"
    if {r["amount"]: r["actual"] for r in baseline} != {99: 5, 100: 5, 101: 0}:
        return 2, "基线未复现仅在 100 元时多收 5 元的缺陷。"
    return 0, "基线复现缺陷，候选版本在三个金额上均符合规格。"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        args.out.mkdir(mode=0o700, parents=True)
    except OSError:
        parser.error("无法创建证据目录，请提供可写且尚不存在的新目录。")

    report = {
        "case": args.case,
        "claim": "候选版本修正 100 元订单的运费，并保持 99 和 101 元订单的正确运费。",
        "python": sys.version.split()[0],
        "sha256": {},
    }
    for filename in ("demo.py", "shipping.py"):
        path = HERE / filename
        if path.is_file():
            report["sha256"][filename] = hashlib.sha256(path.read_bytes()).hexdigest()
    for role, version in zip(("baseline", "candidate"), CASES[args.case]):
        report[role] = [observe(version, amount) for amount in SPEC]
    code, reason = assess(report["baseline"], report["candidate"])
    verdict = ("支持", "反驳", "证据不足")[code]
    report.update(verdict=verdict, reason=reason, exit_code=code)
    data = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    (args.out / "evidence.json").write_text(data, encoding="utf-8")
    print(verdict, reason)
    return code


if __name__ == "__main__":
    try:
        sys.exit(main())
    except OSError:
        sys.exit(2)
