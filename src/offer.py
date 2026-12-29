"""An unconditional cash offer, seen as a put option held by every shareholder."""
from datetime import date
from math import erf, exp, log, sqrt


def normal_cdf(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


def call(s, k, t, vol):
    if t <= 0:
        return max(s - k, 0.0)
    q = vol * sqrt(t)
    d = log(s / k) / q + q / 2
    return s * normal_cdf(d) - k * normal_cdf(d - q)


def years(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days / 365


def highest_value_without_offer(price, offer, today, close, vol, rate, settle_days, noise):
    """Highest price the share could be worth without the offer, given today's market price.

    Until the close, a share is worth the offer plus a call on the share without the offer.
    If the market pays almost nothing above the offer, that call is almost worthless, so
    the share without the offer must be well below the offer. `noise` is added to the
    observed premium, which makes the limit higher, hence more cautious.
    """
    t = years(today, close)
    paid = max(price - offer * exp(-rate * (t + settle_days / 365)), 0.0) + noise
    lo, hi = 0.3 * offer, 1.5 * offer
    for _ in range(100):
        mid = (lo + hi) / 2
        if call(mid, offer, t, vol) < paid:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def price_without_offer(last_free_price, dividend, market_move, beta):
    """Last price before the offer, less the dividend paid since, moved with the market."""
    return (last_free_price - dividend) * (1 + beta * market_move)
