"""Day-count conventions CLI.

    python cli.py --demo
    python cli.py --start 2020-01-01 --end 2020-07-01 --convention 30/360
    python cli.py --accrued --face 1000 --coupon 0.05 --start 2020-01-01 \
        --settlement 2020-04-01 --end 2020-07-01 --convention 30/360 --freq 2
"""
from __future__ import annotations

import argparse

from daycount import CONVENTIONS, accrued_interest, day_count, year_fraction


def _demo():
    start, end = "2020-01-01", "2021-01-01"
    print(f"From {start} to {end} (2020 is a leap year):\n")
    print(f"  {'convention':10} {'days':>6} {'year frac':>11}")
    for c in CONVENTIONS:
        print(f"  {c:10} {day_count(start, end, c):>6} {year_fraction(start, end, c):>11.6f}")
    print("\nAccrued interest: 1000 face, 5% semiannual, settle halfway (30/360):")
    a = accrued_interest(1000, 0.05, "2020-01-01", "2020-04-01", "2020-07-01", "30/360")
    print(f"  {a:.4f}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Day-count conventions & accrued interest")
    parser.add_argument("--start")
    parser.add_argument("--end")
    parser.add_argument("--settlement")
    parser.add_argument("--convention", default="ACT/365", choices=CONVENTIONS)
    parser.add_argument("--accrued", action="store_true")
    parser.add_argument("--face", type=float, default=1000)
    parser.add_argument("--coupon", type=float, default=0.05)
    parser.add_argument("--freq", type=int, default=2)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args(argv)

    if args.demo:
        _demo()
        return
    if args.accrued and args.start and args.settlement and args.end:
        a = accrued_interest(args.face, args.coupon, args.start, args.settlement,
                             args.end, args.convention, args.freq)
        print(f"Accrued interest ({args.convention}): {a:.4f}")
        return
    if args.start and args.end:
        print(f"days ({args.convention}):        {day_count(args.start, args.end, args.convention)}")
        print(f"year fraction ({args.convention}): {year_fraction(args.start, args.end, args.convention):.6f}")
        return
    parser.print_help()


if __name__ == "__main__":
    main()
