#!/usr/bin/env python3
"""配对耗时比较。每行一个独立单位，越小越好。只判断指标，不判断实验设计。"""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
from statistics import median


def number(text):
    value = float(text)
    if not (0 <= value < float("inf")):
        raise ValueError("需要非负有限数")
    return Fraction(str(value))


def read_pairs(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, []) != ["unit", "before", "after"]:
            raise ValueError("表头必须为 unit,before,after")
        seen = set()
        gains = []
        for row in rows:
            if len(row) != 3:
                raise ValueError(f"第 {rows.line_num} 行缺列或多列")
            unit, before, after = (x.strip() for x in row)
            if not unit or unit in seen:
                raise ValueError(f"第 {rows.line_num} 行单位为空或重复")
            seen.add(unit)
            a, b = number(before), number(after)
            if a <= 0 or b <= 0:
                raise ValueError("耗时必须大于 0")
            gains.append(100 * (1 - b / a))
    if not gains:
        raise ValueError("没有配对数据")
    return sorted(gains)


def interval(values):
    """Sorted independent observations. Invert the two-sided sign test for the median."""
    n = len(values)
    mass, cumulative = 1, 0
    # Each tail has probability <= 0.025. Use integers to avoid rounding errors.
    limit = (1 << n) // 40
    k = 0
    while cumulative + mass <= limit:
        cumulative += mass
        k += 1
        mass = mass * (n - k + 1) // k
    return (values[k - 1], values[-k]) if k else None


def analyze(gains, target):
    bounds = interval(gains)
    status = "证据不足"
    if bounds:
        lo, hi = bounds
        if lo >= target:
            status = "支持"
        elif hi < target:
            status = "反驳"
    return {
        "units": len(gains), "minimum_reduction_pct": float(target),
        "median_paired_reduction_pct": float(median(gains)),
        "median_ci95_pct": list(map(float, bounds)) if bounds else None,
        "metric_verdict": status,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--min-pct", required=True, help="预定的最小降幅，单位为百分数")
    args = parser.parse_args()
    try:
        target = number(args.min_pct)
        if target > 100:
            raise ValueError("降幅不能大于 100%")
        result = analyze(read_pairs(args.csv), target)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, csv.Error, ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
