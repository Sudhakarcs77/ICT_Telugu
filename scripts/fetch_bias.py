#!/usr/bin/env python3
"""
Fetches 4-hour bias snapshots for BiasTrack and writes data/latest_bias.json.
Uses only the Python standard library (zero pip installs required).

Sources:
- Crypto (BTC/USD, ETH/USD, SOL/USD): Free public CoinGecko API (no key needed)
- Forex / Metals / Indices: Optional Twelve Data API via TWELVE_DATA_API_KEY env var
"""

import datetime
import json
import os
import time
import urllib.parse
import urllib.request

OUTPUT_PATH = "data/latest_bias.json"

COINGECKO_MAP = {
    "BTC/USD": "bitcoin",
    "ETH/USD": "ethereum",
    "SOL/USD": "solana",
}

# Prioritize your core Forex/Metals/Indices pairs (free Twelve Data tiers rate-limit per minute)
TWELVE_DATA_SYMBOLS = [
    "EUR/USD",
    "GBP/USD",
    "USD/JPY",
    "XAU/USD",
    "NAS100",
    "US30",
    "SPX500",
]


def http_get_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "BiasTrack-GitHubAction/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_crypto(assets, now_iso):
    try:
        ids = ",".join(COINGECKO_MAP.values())
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd&include_24hr_change=true"
        data = http_get_json(url)
        count = 0
        for symbol, cg_id in COINGECKO_MAP.items():
            info = data.get(cg_id) or {}
            chg = info.get("usd_24h_change")
            if isinstance(chg, (int, float)):
                h4 = "BULL" if chg > 1.0 else "BEAR" if chg < -1.0 else "RANGE"
                assets[symbol] = {"H4": h4, "updatedAt": now_iso, "source": "coingecko"}
                count += 1
        print(f"CoinGecko updated {count} crypto asset(s).")
    except Exception as exc:
        print(f"CoinGecko fetch skipped: {exc}")


def fetch_twelve_data(assets, now_iso, api_key):
    count = 0
    for symbol in TWELVE_DATA_SYMBOLS:
        try:
            q_sym = urllib.parse.quote(symbol, safe="")
            url = (
                f"https://api.twelvedata.com/time_series"
                f"?symbol={q_sym}&interval=4h&outputsize=2&apikey={urllib.parse.quote(api_key, safe='')}"
            )
            data = http_get_json(url)
            values = data.get("values") or []
            if len(values) >= 2:
                close_now = float(values[0]["close"])
                close_prev = float(values[1]["close"])
                diff_pct = ((close_now - close_prev) / close_prev) * 100.0
                h4 = "BULL" if diff_pct > 0.05 else "BEAR" if diff_pct < -0.05 else "RANGE"
                assets[symbol] = {"H4": h4, "updatedAt": now_iso, "source": "twelvedata"}
                count += 1
            else:
                msg = data.get("message") or "no candle data"
                print(f"Skipped {symbol}: {msg}")
        except Exception as exc:
            print(f"Error fetching {symbol}: {exc}")
        time.sleep(8)  # Stay within free-tier per-minute rate limits
    print(f"Twelve Data updated {count} asset(s).")


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    assets = {}
    if os.path.exists(OUTPUT_PATH):
        try:
            existing = json.load(open(OUTPUT_PATH, "r", encoding="utf-8"))
            if isinstance(existing.get("assets"), dict):
                assets = existing["assets"]
        except Exception:
            pass

    fetch_crypto(assets, now_iso)

    api_key = os.environ.get("TWELVE_DATA_API_KEY", "").strip()
    if api_key:
        fetch_twelve_data(assets, now_iso, api_key)
    else:
        print("TWELVE_DATA_API_KEY not set — updated Crypto only.")

    payload = {
        "updated_at": now_iso,
        "schedule": "0 */4 * * *",
        "assets": assets,
    }
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {OUTPUT_PATH} ({len(assets)} assets).")


if __name__ == "__main__":
    main()
