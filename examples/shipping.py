#!/usr/bin/env python3
"""演练用 CLI。订单金额为非负整数元，满 100 元免运费，未满收 5 元。"""

import argparse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=("old", "fixed", "fake"))
    parser.add_argument("amount", type=int)
    args = parser.parse_args()
    if args.amount < 0:
        parser.error("金额不能为负")

    if args.version == "old":
        print(0 if args.amount > 100 else 5)
    elif args.version == "fixed":
        print(0 if args.amount >= 100 else 5)
    else:
        print(0)  # 伪修复让所有订单都免运费。


if __name__ == "__main__":
    main()
