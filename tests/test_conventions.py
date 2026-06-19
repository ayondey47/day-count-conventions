import pytest

from daycount import accrued_interest, day_count, year_fraction


def test_30_360_half_year():
    assert day_count("2020-01-01", "2020-07-01", "30/360") == 180
    assert year_fraction("2020-01-01", "2020-07-01", "30/360") == pytest.approx(0.5)


def test_30_360_end_of_month_rule():
    # d1=31 -> 30; d2=31 with d1=30 -> 30.
    assert day_count("2020-01-31", "2020-02-29", "30/360") == 29
    assert day_count("2020-01-31", "2020-07-31", "30/360") == 180


def test_30e_360_caps_day_31():
    # European caps both endpoints at 30 regardless.
    assert day_count("2020-01-31", "2020-07-31", "30E/360") == 180


def test_act_360_and_365_leap_year():
    # 2020 is a leap year: 366 actual days.
    assert day_count("2020-01-01", "2021-01-01", "ACT/360") == 366
    assert year_fraction("2020-01-01", "2021-01-01", "ACT/360") == pytest.approx(366 / 360)
    assert year_fraction("2020-01-01", "2021-01-01", "ACT/365") == pytest.approx(366 / 365)


def test_act_act_full_leap_year_is_one():
    assert year_fraction("2020-01-01", "2021-01-01", "ACT/ACT") == pytest.approx(1.0)


def test_act_act_full_nonleap_year_is_one():
    assert year_fraction("2021-01-01", "2022-01-01", "ACT/ACT") == pytest.approx(1.0)


def test_act_act_spans_leap_boundary():
    # Spans the second half of leap-year 2020 into 2021; ISDA splits by year and
    # discounts each stub by that year's own day count.
    yf = year_fraction("2020-07-01", "2021-07-01", "ACT/ACT")
    # Decompose: rest of 2020 over 366 + start of 2021 over 365.
    from datetime import date
    d1 = (date(2021, 1, 1) - date(2020, 7, 1)).days / 366
    d2 = (date(2021, 7, 1) - date(2021, 1, 1)).days / 365
    assert yf == pytest.approx(d1 + d2)
    assert 0.99 < yf < 1.0   # just under a year because of the 366 denominator


def test_accrued_interest_half_period_30_360():
    # 5% semiannual on 1000 -> 25 coupon; halfway through -> 12.5 accrued.
    a = accrued_interest(1000, 0.05, "2020-01-01", "2020-04-01", "2020-07-01",
                         "30/360", frequency=2)
    assert a == pytest.approx(12.5)


def test_accrued_zero_at_period_start():
    a = accrued_interest(1000, 0.05, "2020-01-01", "2020-01-01", "2020-07-01", "30/360")
    assert a == pytest.approx(0.0)


def test_accrued_full_at_period_end():
    a = accrued_interest(1000, 0.05, "2020-01-01", "2020-07-01", "2020-07-01", "30/360")
    assert a == pytest.approx(25.0)


def test_accrued_validation():
    with pytest.raises(ValueError):
        accrued_interest(1000, 0.05, "2020-01-01", "2020-08-01", "2020-07-01", "30/360")
    with pytest.raises(ValueError):
        accrued_interest(1000, 0.05, "2020-01-01", "2020-04-01", "2020-07-01", "30/360", 0)


def test_unknown_convention_raises():
    with pytest.raises(ValueError):
        year_fraction("2020-01-01", "2021-01-01", "ACT/366")
