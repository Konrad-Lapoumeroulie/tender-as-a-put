"""Rebuild every number and the figure: python src/run.py"""
import csv
import json
from math import comb, log, sqrt
from pathlib import Path
from statistics import mean, median, stdev

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import dcf
import offer
import prices

ROOT = Path(__file__).parents[1]
OUT = ROOT / "results"
DIVIDEND, CASH, NET = 1.70, 30.00, 28.30        # 2024 dividend, offer before and after it
FREE_DAY, LAST_DAY = "2025-01-30", "2025-08-13"  # last price before the offer leaked, last day to tender
SAFE_DAY = "2025-07-28"                          # result published: more than 50% tendered, the offer is certain
RATE, SETTLE, TICK = 0.02, 8, 0.02               # assumptions: euro cash rate, days to be paid, one price step


def valuation():
    ranked = dcf.calibrate()
    plans = [p for _, p in ranked[:10]]
    best = plans[0]
    v = dcf.value_per_share

    def band(f):
        values = [f(p) for p in plans]
        return {"best": round(values[0], 2), "low": round(min(values), 2), "high": round(max(values), 2)}

    r = dcf.REPORT
    equity, debt = 26.82 * r["shares_m"], r["net_debt"]
    market_beta = beta("VRLA.PA", "^FCHI", "2023-01-01", FREE_DAY)
    wide_beta = beta("VRLA.PA", "^STOXX", "2023-01-01", FREE_DAY)
    unlever = 1 / (1 + (1 - r["tax"] / 100) * debt / equity)
    rate_from = lambda b: r["risk_free"] + r["country_premium"] + r["market_premium"] * b
    return {
        "plan": dict(zip(["sales_growth", "capex", "depreciation", "first_flow_years"], best)),
        "rmse_fitted_grid": round(ranked[0][0], 2),
        "rmse_unseen_grid": round(dcf.rmse(dcf.grid_errors(best, "grid_margin")), 2),
        "expert_value_rebuilt": band(lambda p: v(8.8, 2, 27, p)),
        "terminal_share": round(v(8.8, 2, 27, best, split=True)[1], 2),
        "needed_for_offer": {
            "wacc": band(lambda p: dcf.solve(lambda x: v(x, 2, 27, p), CASH, 6, 20)),
            "margin": band(lambda p: dcf.solve(lambda x: v(8.8, 2, x, p), CASH, 15, 30)),
            "growth": band(lambda p: dcf.solve(lambda x: v(8.8, x, 27, p), CASH, -9, 3))},
        "value_if": {
            "margin 24.0 (2016-2024 average)": band(lambda p: v(8.8, 2, 24.0, p)),
            "margin 25.8 (offer banks)": band(lambda p: v(8.8, 2, 25.8, p)),
            "wacc 8.7 (offer banks)": band(lambda p: v(8.7, 2, 27, p))},
        "wacc_equal_to_margin_24": band(lambda p: dcf.solve(lambda x: v(x, 2, 27, p), v(8.8, 2, 24.0, p), 6, 20)),
        "equity_beta": market_beta,
        "wacc_from_own_beta": {k: round(rate_from(market_beta[k] * unlever), 1) for k in ("beta", "low", "high")},
        "wacc_from_own_beta_stoxx": {k: round(rate_from(wide_beta[k] * unlever), 1) for k in ("beta", "low", "high")},
    }


def weekly(series, days):
    return [log(series[b] / series[a]) for a, b in zip(days[:-5:5], days[5::5])]


def beta(stock, index, start, end):
    a, b = prices.closes(stock), prices.closes(index)
    days = sorted(d for d in a.keys() & b.keys() if start <= d <= end)
    y, x = weekly(a, days), weekly(b, days)
    my, mx = mean(y), mean(x)
    sxx = sum((i - mx) ** 2 for i in x)
    slope = sum((i - mx) * (j - my) for i, j in zip(x, y)) / sxx
    noise = sqrt(sum((j - my - slope * (i - mx)) ** 2 for i, j in zip(x, y)) / (len(x) - 2) / sxx)
    return {"beta": round(slope, 2), "low": round(slope - 1.96 * noise, 2),
            "high": round(slope + 1.96 * noise, 2), "weeks": len(x)}


def verallia():
    p, index = prices.closes("VRLA.PA"), prices.closes("^STOXX")
    past = [p[d] for d in sorted(p) if "2024-01-30" <= d <= FREE_DAY]
    vol = stdev([log(b / a) for a, b in zip(past, past[1:])]) * sqrt(252)
    window = [d for d in sorted(p) if SAFE_DAY <= d <= "2025-08-06"]     # at least one week of option life left
    limits = {str(k): median(offer.highest_value_without_offer(p[d], NET, d, LAST_DAY, k * vol, RATE, SETTLE, TICK)
                             for d in window) for k in (0.75, 1, 1.25)}
    move = prices.on(index, LAST_DAY) / prices.on(index, FREE_DAY) - 1
    month = [d for d in sorted(p) if d <= FREE_DAY][-20:]
    month_move = prices.on(index, LAST_DAY) / mean(prices.on(index, d) for d in month) - 1
    return {
        "volatility_before_offer": round(vol, 2),
        "highest_value_without_offer": {k: round(v, 2) for k, v in limits.items()},
        "market_move": round(move, 3),
        "estimate_without_offer": round(offer.price_without_offer(prices.on(p, FREE_DAY), DIVIDEND, move, 1.0), 2),
        "estimate_from_20_day_average": round(offer.price_without_offer(mean(p[d] for d in month), DIVIDEND,
                                                                        month_move, 1.0), 2),
        "close_last_day": round(p[LAST_DAY], 2),
        "closes_after": {str(n): round(prices.after(p, LAST_DAY, n), 2) for n in (1, 2, 3, 5, 20, 60)},
        "last_close": ["2026-12-28", round(p["2026-12-28"], 2)],
    }


def offer_in_yahoo_units(e, p):
    """Yahoo rescales old prices after some share issues and special dividends. In a simplified offer the
    bidder's broker buys on the exchange at the offer price, so the median close of the last ten sessions is the offer."""
    if e["scale"] == "offer_period":
        return median([p[d] for d in sorted(p) if d <= e["last_day"]][-10:])
    return float(e["offer"]) * float(e["scale"])


def events():
    index = prices.closes("^STOXX")
    rows = []
    for e in csv.DictReader((ROOT / "data" / "offers.csv").open()):
        h, day = prices.history(e["ticker"]), e["last_day"]
        p, k = h["closes"], offer_in_yahoo_units(e, h["closes"])
        row = {"company": e["company"], "last_day": day, "offer": float(e["offer"]),
               "gap_last_day": prices.on(p, day) / k - 1}
        for n in (1, 5, 20):
            q = prices.after(p, day, n, h["dividends"])
            m = prices.after(index, day, n)
            row[f"after_{n}"] = q / k - 1 if q else None
            row[f"excess_{n}"] = q / k - m / prices.on(index, day) if q and m else None
        rows.append(row)
    return rows


def sign_test(values):
    """Chance of at least this many falls if a fall and a rise were equally likely."""
    n, falls = len(values), sum(v < 0 for v in values)
    return falls, n, sum(comb(n, i) for i in range(falls, n + 1)) / 2 ** n


def figure(rows):
    p = prices.closes("VRLA.PA")
    days = [d for d in sorted(p) if "2025-01-02" <= d <= "2025-12-31"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.25, 1]})
    a.plot(range(len(days)), [p[d] for d in days], color="#1f4e79", lw=1.6)
    i, j = days.index("2025-05-15"), days.index(LAST_DAY)
    a.hlines(NET, i, j, color="#c0504d", lw=1.6)
    a.text(i + 2, NET + 0.45, "cash offer 28.30", color="#c0504d", fontsize=9)
    a.axvline(j, color="grey", lw=0.8, ls=":")
    a.text(j + 3, 31.2, "last day to tender\n13 Aug 2025", fontsize=8.5, color="grey", va="top")
    ticks = [next(k for k, d in enumerate(days) if d[:7] == m) for m in ("2025-01", "2025-04", "2025-07", "2025-10")]
    a.set_xticks(ticks, ["Jan 2025", "Apr", "Jul", "Oct"])
    a.set_title("Verallia share price, euros", loc="left", fontsize=11)
    shown = sorted((r for r in rows if r["excess_5"] is not None), key=lambda r: r["excess_5"], reverse=True)
    values = [100 * r["excess_5"] for r in shown]
    b.barh(range(len(shown)), values, color=["#c0504d" if v < 0 else "#1f4e79" for v in values])
    b.set_yticks(range(len(shown)), [f"{r['company']} {r['last_day'][:4]}" for r in shown], fontsize=8.5)
    b.axvline(0, color="black", lw=0.8)
    b.set_title("Five sessions after the last day: price against\nthe offer, less the market move, %", loc="left",
                fontsize=11)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "figure.png", dpi=150)


def main():
    OUT.mkdir(exist_ok=True)
    rows = events()
    pinned = [r for r in rows if r["gap_last_day"] <= 0.01]
    summary = {"valuation": valuation(), "verallia": verallia(), "offers": rows, "pinned": {}}
    for n in (1, 5, 20):
        x = [r[f"excess_{n}"] for r in pinned if r[f"excess_{n}"] is not None]
        falls, total, chance = sign_test(x)
        summary["pinned"][str(n)] = {"mean": mean(x), "median": median(x), "falls": falls, "offers": total,
                                     "sign_test": chance,
                                     "falls_before_market": sum(r[f"after_{n}"] < 0 for r in pinned)}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    figure(pinned)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
