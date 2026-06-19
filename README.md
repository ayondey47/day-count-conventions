# Day-Count Conventions

[![tests](https://github.com/ayondey47/day-count-conventions/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/day-count-conventions/actions/workflows/tests.yml)

The **day-count conventions** that govern how interest accrues on bonds and money-
market instruments — day counts, year fractions, and **accrued interest** — in
pure Python.

| Convention | Year fraction |
|------------|---------------|
| `30/360` | US/NASD 30/360 |
| `30E/360` | European 30/360 |
| `ACT/360` | actual days / 360 (money markets) |
| `ACT/365` | actual days / 365 (fixed) |
| `ACT/ACT` | ISDA actual/actual (split by calendar year) |

## Use it

```bash
python cli.py --demo
python cli.py --start 2020-01-01 --end 2020-07-01 --convention 30/360
python cli.py --accrued --face 1000 --coupon 0.05 \
    --start 2020-01-01 --settlement 2020-04-01 --end 2020-07-01 --convention 30/360
```

```python
from daycount import day_count, year_fraction, accrued_interest

day_count("2020-01-01", "2020-07-01", "30/360")        # 180
year_fraction("2020-01-01", "2021-01-01", "ACT/ACT")   # 1.0 (full leap year)

# Accrued interest from last coupon to settlement:
accrued_interest(face=1000, coupon_rate=0.05,
                 period_start="2020-01-01", settlement="2020-04-01",
                 period_end="2020-07-01", convention="30/360", frequency=2)   # 12.5
```

Dates accept `datetime.date` or ISO `YYYY-MM-DD` strings.

## Why it matters

The same bond accrues different interest under different conventions. The tests
pin each convention to known values — the 30/360 end-of-month rules, ACT/360 vs
ACT/365 over a leap year, ACT/ACT splitting a period across a leap-year boundary
(and the subtlety that the second half of a leap year is worth slightly *under*
half a year), and accrued interest at the start, middle, and end of a coupon
period.

## Tests

```bash
pytest -q
```

Python 3.10 / 3.11 / 3.12. Stdlib only.

---

*Part of a fixed-income / finance portfolio by
[Ayon Dey](https://github.com/ayondey47). MIT licensed.*
