"""Day-count conventions used to price and accrue interest on bonds.

Supported conventions:

* ``30/360``     -- US/NASD 30/360.
* ``30E/360``    -- European 30/360.
* ``ACT/360``    -- actual days over a 360-day year (money markets).
* ``ACT/365``    -- actual days over a fixed 365-day year.
* ``ACT/ACT``    -- ISDA actual/actual (splits the period by calendar year).
"""
from __future__ import annotations

import calendar
from datetime import date, datetime

CONVENTIONS = ["30/360", "30E/360", "ACT/360", "ACT/365", "ACT/ACT"]


def _as_date(value) -> date:
    if isinstance(value, date):
        return value
    return datetime.strptime(value, "%Y-%m-%d").date()


def _thirty_360(start: date, end: date, european: bool) -> int:
    d1, d2 = start.day, end.day
    if european:
        if d1 == 31:
            d1 = 30
        if d2 == 31:
            d2 = 30
    else:  # US / NASD
        if d1 == 31:
            d1 = 30
        if d2 == 31 and d1 == 30:
            d2 = 30
    return 360 * (end.year - start.year) + 30 * (end.month - start.month) + (d2 - d1)


def day_count(start, end, convention: str = "ACT/365") -> int:
    """Number of days between two dates under a convention's numerator."""
    start, end = _as_date(start), _as_date(end)
    if convention not in CONVENTIONS:
        raise ValueError(f"unknown convention {convention!r}; choose from {CONVENTIONS}")
    if convention == "30/360":
        return _thirty_360(start, end, european=False)
    if convention == "30E/360":
        return _thirty_360(start, end, european=True)
    # All ACT conventions use the actual calendar day difference.
    return (end - start).days


def _act_act_isda(start: date, end: date) -> float:
    if start == end:
        return 0.0
    if start.year == end.year:
        denom = 366 if calendar.isleap(start.year) else 365
        return (end - start).days / denom

    # Stub at the start year.
    denom_start = 366 if calendar.isleap(start.year) else 365
    yf = (date(start.year + 1, 1, 1) - start).days / denom_start
    # Whole calendar years in between.
    yf += (end.year - start.year - 1)
    # Stub in the end year.
    denom_end = 366 if calendar.isleap(end.year) else 365
    yf += (end - date(end.year, 1, 1)).days / denom_end
    return yf


def year_fraction(start, end, convention: str = "ACT/365") -> float:
    """Year fraction between two dates under the given convention."""
    start, end = _as_date(start), _as_date(end)
    if convention in ("30/360", "30E/360"):
        return _thirty_360(start, end, european=(convention == "30E/360")) / 360.0
    if convention == "ACT/360":
        return (end - start).days / 360.0
    if convention == "ACT/365":
        return (end - start).days / 365.0
    if convention == "ACT/ACT":
        return _act_act_isda(start, end)
    raise ValueError(f"unknown convention {convention!r}; choose from {CONVENTIONS}")


def accrued_interest(face: float, coupon_rate: float, period_start, settlement,
                     period_end, convention: str = "30/360", frequency: int = 2) -> float:
    """Accrued interest from the last coupon date to settlement.

    ``coupon_rate`` is the annual rate; ``frequency`` is coupons per year. The
    accrued fraction is the convention's day count from ``period_start`` to
    ``settlement`` over the full coupon period.
    """
    period_start = _as_date(period_start)
    settlement = _as_date(settlement)
    period_end = _as_date(period_end)
    if not period_start <= settlement <= period_end:
        raise ValueError("settlement must fall within [period_start, period_end]")
    if frequency <= 0:
        raise ValueError("frequency must be positive")

    coupon = face * coupon_rate / frequency
    full = day_count(period_start, period_end, convention)
    if full == 0:
        return 0.0
    accrued_days = day_count(period_start, settlement, convention)
    return coupon * accrued_days / full
