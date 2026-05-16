#!/usr/bin/env python3
"""Voer een backtest uit op historische Binance data.

Gebruik:
    python backtest.py                        # RSI, 500 periodes
    python backtest.py --strategy sma         # SMA crossover
    python backtest.py --strategy combined    # RSI + SMA gecombineerd
    python backtest.py --interval 4h --limit 300
    python backtest.py --symbols BTCUSDT ETHUSDT SOLUSDT

Beschikbare strategieën: rsi, sma, combined
Beschikbare intervallen:  1m 5m 15m 1h 4h 1d
"""

import argparse
from crypto_bot.backtest import run_backtest

parser = argparse.ArgumentParser(description="Crypto Backtest Tool")
parser.add_argument("--strategy", default="rsi", choices=["rsi", "sma", "combined"],
                    help="Handelsstrategie")
parser.add_argument("--interval", default="1h",
                    help="Candlestick interval (bijv. 1h, 4h, 1d)")
parser.add_argument("--limit", type=int, default=500,
                    help="Aantal periodes om te analyseren")
parser.add_argument("--balance", type=float, default=100.0,
                    help="Startkapitaal in USDT/EUR")
parser.add_argument("--trade-pct", type=float, default=0.25,
                    help="Percentage van saldo per trade (0.25 = 25%%)")
parser.add_argument("--symbols", nargs="+",
                    help="Trading pairs (bijv. BTCUSDT ETHUSDT SOLUSDT)")

args = parser.parse_args()

run_backtest(
    symbols=args.symbols,
    strategy_name=args.strategy,
    interval=args.interval,
    limit=args.limit,
    initial_balance=args.balance,
    trade_pct=args.trade_pct,
)
