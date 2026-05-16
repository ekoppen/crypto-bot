"""Crypto marktdata via CoinGecko (gratis, geen API key nodig)."""

import time
import requests

COINGECKO_URL = "https://api.coingecko.com/api/v3"

SYMBOL_MAP: dict[str, str] = {
    "BTCUSDT": "bitcoin",
    "ETHUSDT": "ethereum",
    "SOLUSDT": "solana",
    "BNBUSDT": "binancecoin",
    "ADAUSDT": "cardano",
    "XRPUSDT": "ripple",
    "DOGEUSDT": "dogecoin",
    "MATICUSDT": "matic-network",
    "DOTUSDT": "polkadot",
    "LINKUSDT": "chainlink",
}

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "crypto-paper-trader/1.0"})


def _coin_id(symbol: str) -> str:
    return SYMBOL_MAP.get(symbol.upper(), symbol.upper().replace("USDT", "").lower())


def _get(path: str, params: dict) -> dict | list:
    for attempt in range(4):
        try:
            r = SESSION.get(f"{COINGECKO_URL}{path}", params=params, timeout=15)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def get_price(symbol: str) -> float:
    coin = _coin_id(symbol)
    data = _get("/simple/price", {"ids": coin, "vs_currencies": "usd"})
    return float(data[coin]["usd"])


def get_klines(symbol: str, interval: str = "1h", limit: int = 200) -> list[dict]:
    """Haal historische OHLCV data op.

    CoinGecko market_chart geeft uurlijkse slotprijzen voor ≤90 dagen.
    Voldoende voor RSI (14 periodes) en SMA (tot 200 periodes).
    """
    coin = _coin_id(symbol)

    # Bepaal aantal dagen op basis van interval en gewenste periodes
    interval_hours = {
        "1m": 1 / 60, "5m": 5 / 60, "15m": 0.25,
        "1h": 1, "2h": 2, "4h": 4, "6h": 6, "12h": 12, "1d": 24,
    }
    hours_per_candle = interval_hours.get(interval, 1)
    days_needed = max(2, int(limit * hours_per_candle / 24) + 2)
    days_needed = min(days_needed, 90)

    data = _get(f"/coins/{coin}/market_chart", {
        "vs_currency": "usd",
        "days": days_needed,
        "interval": "hourly",
    })

    prices = data["prices"]  # [[timestamp_ms, price], ...]
    candles = [
        {
            "open_time": int(ts),
            "open": float(price),
            "high": float(price),
            "low": float(price),
            "close": float(price),
            "volume": 0.0,
        }
        for ts, price in prices
    ]
    return candles[-limit:]
