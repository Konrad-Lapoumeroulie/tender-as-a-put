"""Daily closes from Yahoo Finance, cached locally and never committed."""
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CACHE = Path(__file__).parents[1] / "cache"


def history(symbol, start="2014-01-01"):
    """Closes adjusted for splits but not for dividends, and dividends by ex-date."""
    CACHE.mkdir(exist_ok=True)
    path = CACHE / (symbol.replace("^", "_") + ".json")
    if not path.exists():
        first = int(datetime.fromisoformat(start).replace(tzinfo=timezone.utc).timestamp())
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol.replace('^', '%5E')}"
               f"?period1={first}&period2={int(time.time())}&interval=1d&events=div")
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=30) as answer:
            result = json.load(answer)["chart"]["result"][0]
        shift = result["meta"].get("gmtoffset", 0)
        day = lambda t: str(datetime.fromtimestamp(t + shift, timezone.utc).date())
        values = result["indicators"]["quote"][0]["close"]
        paid = result.get("events", {}).get("dividends", {}).values()
        path.write_text(json.dumps({"closes": {day(t): v for t, v in zip(result["timestamp"], values) if v},
                                    "dividends": {day(x["date"]): x["amount"] for x in paid}}))
    return json.loads(path.read_text())


def closes(symbol):
    return history(symbol)["closes"]


def on(series, day):
    """Last close on or before a date."""
    return series[max(d for d in series if d <= day)]


def after(series, day, n, dividends=None):
    """Close n trading sessions after a date plus dividends paid since, or None if not reached yet."""
    later = sorted(d for d in series if d > day)
    if len(later) < n:
        return None
    return series[later[n - 1]] + sum(v for d, v in (dividends or {}).items() if day < d <= later[n - 1])
