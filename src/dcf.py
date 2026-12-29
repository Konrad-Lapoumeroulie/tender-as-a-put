"""Rebuild the independent expert's DCF of Verallia from what the report discloses.

The report hides the yearly business plan. Four numbers are therefore fitted, on the
growth grid only (25 published values). The margin grid (20 further values) is kept
aside to check the rebuild.
"""
import json
from itertools import product
from pathlib import Path

REPORT = json.loads((Path(__file__).parents[1] / "data" / "expert_report.json").read_text())
WC_SHARE = 2.0      # working capital tied up by new sales, % of the sales increase (assumption)


def value_per_share(wacc, growth, margin, plan, r=REPORT, split=False):
    """Euros per share, 2024 dividend still attached. Rates and margins in %."""
    g1, capex, depreciation, first_flow = plan
    w, g, tax = wacc / 100, growth / 100, r["tax"] / 100
    end = r["plan_margin_2027"]
    start = 24.4                                    # 2024 margin, published
    margins = [start + (end - start) / 3, start + 2 * (end - start) / 3, end, (end + margin) / 2, margin]
    capexes = [capex] * 3 + [r["extrapolation_capex"]] * 2

    def cash(sales, before, m, cx, da):
        ebitda = sales * m / 100
        return (ebitda - tax * (ebitda - sales * da / 100) - sales * cx / 100
                - WC_SHARE / 100 * (sales - before))

    sales, pv = r["revenue_2024"], 0.0
    for i in range(5):
        before = sales
        sales *= 1 + (g1 if i < 3 else 2.0) / 100
        pv += cash(sales, before, margins[i], capexes[i], depreciation) / (1 + w) ** (first_flow + i)
    before = sales
    sales *= 1 + g
    # In perpetuity, depreciation is set equal to capex.
    flow = cash(sales, before, margin, r["terminal_capex"], r["terminal_capex"])
    terminal = flow / (w - g) / (1 + w) ** (first_flow + 4)
    price = (pv + terminal - r["net_debt"]) / r["shares_m"]
    return (price, terminal / (pv + terminal)) if split else price


def grid_errors(plan, name, r=REPORT):
    out = []
    for key, row in r[name].items():
        for wacc, published in zip(r["wacc_axis"], row):
            g, m = (float(key), r["terminal_margin"]) if name == "grid_growth" else (r["growth"], float(key))
            if name == "grid_margin" and m == r["terminal_margin"]:
                continue                            # same row as in the growth grid
            out.append(value_per_share(wacc, g, m, plan) - published)
    return out


def rmse(errors):
    return (sum(e * e for e in errors) / len(errors)) ** 0.5


def calibrate():
    """All plans ranked by fit on the growth grid."""
    plans = product((0, 1, 2, 3, 4), (7.5, 8.0, 8.5, 9.0, 9.5), (8.0, 9.0, 10.0), (0.5, 0.75, 1.0))
    return sorted((rmse(grid_errors(p, "grid_growth")), p) for p in plans)


def solve(f, target, lo, hi):
    """Bisection for a monotonic f."""
    rising = f(hi) > f(lo)
    if not min(f(lo), f(hi)) <= target <= max(f(lo), f(hi)):
        raise ValueError("target outside the search range")
    for _ in range(100):
        mid = (lo + hi) / 2
        if (f(mid) < target) == rising:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2
