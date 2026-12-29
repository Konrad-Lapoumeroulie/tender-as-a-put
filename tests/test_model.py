import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
import dcf
import offer


PLAN = dcf.calibrate()[0][1]


def test_rebuild_matches_values_it_was_not_fitted_on():
    errors = dcf.grid_errors(PLAN, "grid_margin")
    assert len(errors) == 20
    assert dcf.rmse(errors) < 0.30


def test_central_value():
    assert dcf.value_per_share(8.8, 2.0, 27.0, PLAN) == pytest.approx(31.7, abs=0.2)


def test_expert_rate_adds_up():
    r = dcf.REPORT
    rate = r["risk_free"] + r["asset_beta"] * r["market_premium"] + r["country_premium"]
    assert rate == pytest.approx(r["wacc"], abs=0.05)


def test_value_moves_the_right_way():
    v = dcf.value_per_share
    assert v(9.3, 2, 27, PLAN) < v(8.8, 2, 27, PLAN) < v(8.8, 2.5, 27, PLAN)
    assert v(8.8, 2, 24, PLAN) < v(8.8, 2, 27, PLAN)


def test_solve_both_directions():
    assert dcf.solve(lambda x: x * x, 9, 0, 10) == pytest.approx(3)
    assert dcf.solve(lambda x: 10 - x, 4, 0, 10) == pytest.approx(6)
    with pytest.raises(ValueError):
        dcf.solve(lambda x: x, 50, 0, 10)


def test_call_known_value_and_limits():
    assert offer.call(100, 100, 1, 0.20) == pytest.approx(7.9656, abs=1e-3)     # Black, zero rate
    assert offer.call(30, 28.3, 0, 0.3) == pytest.approx(1.7)
    assert offer.call(10, 28.3, 0.05, 0.3) < 1e-6


def test_limit_recovers_the_share_value_it_was_built_from():
    k, u, vol, rate = 28.3, 27.0, 0.35, 0.02
    t = offer.years("2025-07-28", "2025-08-13")
    from math import exp
    price = k * exp(-rate * (t + 8 / 365)) + offer.call(u, k, t, vol)
    found = offer.highest_value_without_offer(price, k, "2025-07-28", "2025-08-13", vol, rate, 8, 0.0)
    assert found == pytest.approx(u, abs=0.01)
    cautious = offer.highest_value_without_offer(price, k, "2025-07-28", "2025-08-13", vol, rate, 8, 0.02)
    assert cautious > found


def test_price_after_adds_back_dividends_paid_since():
    import prices
    series = {"2025-01-01": 10.0, "2025-01-02": 9.0, "2025-01-03": 8.5}
    assert prices.after(series, "2025-01-01", 1, {"2025-01-02": 1.0}) == 10.0
    assert prices.after(series, "2025-01-01", 2, {"2025-01-01": 1.0}) == 8.5
    assert prices.after(series, "2025-01-01", 3) is None


def test_sign_test():
    import run
    assert run.sign_test([-1] * 14 + [1] * 3)[2] == pytest.approx(834 / 2 ** 17)


def test_every_decision_is_used_once_or_left_out_once():
    import csv
    folder = Path(__file__).parents[1] / "data"
    used = [r["amf_decision"] for r in csv.DictReader((folder / "offers.csv").open())]
    left = [r["amf_decision"] for r in csv.DictReader((folder / "left_out.csv").open())]
    assert (len(used), len(left)) == (23, 16)
    assert len(set(used + left)) == 39
