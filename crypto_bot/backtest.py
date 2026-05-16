"""Backtest: simuleer de strategie op historische crypto data."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from . import client
from .strategy import Signal, STRATEGIES

console = Console()


@dataclass
class BacktestResult:
    symbol: str
    strategy: str
    interval: str
    periods: int
    start_price: float
    end_price: float
    initial_balance: float
    final_balance: float
    trades: list[dict] = field(default_factory=list)

    @property
    def pnl(self) -> float:
        return self.final_balance - self.initial_balance

    @property
    def pnl_pct(self) -> float:
        return self.pnl / self.initial_balance * 100

    @property
    def buy_and_hold_pct(self) -> float:
        return (self.end_price - self.start_price) / self.start_price * 100

    @property
    def wins(self) -> int:
        sells = [t for t in self.trades if t["type"] == "SELL"]
        return sum(1 for t in sells if t["pnl"] > 0)

    @property
    def losses(self) -> int:
        sells = [t for t in self.trades if t["type"] == "SELL"]
        return sum(1 for t in sells if t["pnl"] <= 0)

    @property
    def win_rate(self) -> float:
        total = self.wins + self.losses
        return (self.wins / total * 100) if total > 0 else 0.0


def _simulate(closes: list[float], strategy, initial_balance: float, trade_pct: float) -> list[dict]:
    balance = initial_balance
    holding = 0.0
    avg_buy = 0.0
    trades = []
    min_periods = 60

    for i in range(min_periods, len(closes)):
        window = closes[:i + 1]
        price = closes[i]
        verdict = strategy.evaluate(window)

        if verdict.signal == Signal.BUY and balance >= 10:
            amount = balance * trade_pct
            qty = amount / price
            holding += qty
            avg_buy = (avg_buy * (holding - qty) + amount) / holding if holding > qty else price
            balance -= amount
            trades.append({"type": "BUY", "i": i, "price": price, "qty": qty, "usdt": amount, "pnl": None})

        elif verdict.signal == Signal.SELL and holding > 0:
            revenue = holding * price
            pnl = revenue - holding * avg_buy
            trades.append({"type": "SELL", "i": i, "price": price, "qty": holding, "usdt": revenue, "pnl": pnl})
            balance += revenue
            holding = 0.0
            avg_buy = 0.0

    final = balance + holding * closes[-1]
    return trades, final


def run_backtest(
    symbols: list[str] | None = None,
    strategy_name: str = "rsi",
    interval: str = "1h",
    limit: int = 500,
    initial_balance: float = 100.0,
    trade_pct: float = 0.25,
    config: dict | None = None,
) -> list[BacktestResult]:
    if config is None:
        cfg_path = Path("bot_config.json")
        config = json.loads(cfg_path.read_text()) if cfg_path.exists() else {}
    from .bot import DEFAULT_CONFIG
    full_config = {**DEFAULT_CONFIG, **config}

    if symbols is None:
        symbols = full_config["trading_pairs"]

    strategy = STRATEGIES[strategy_name](full_config)
    results = []

    console.print(f"\n[bold]Backtest starten[/bold]  strategie=[yellow]{strategy_name.upper()}[/yellow]  "
                  f"interval=[yellow]{interval}[/yellow]  periodes=[yellow]{limit}[/yellow]\n")

    for symbol in symbols:
        if results:
            time.sleep(1.5)  # CoinGecko free tier: max ~10-30 req/min
        console.print(f"  Data ophalen voor [cyan]{symbol}[/cyan]...", end=" ")
        try:
            klines = client.get_klines(symbol, interval, limit=limit)
        except Exception as e:
            console.print(f"[red]FOUT: {e}[/red]")
            continue

        closes = [k["close"] for k in klines]
        console.print(f"[green]{len(closes)} kaarsen ontvangen[/green]")

        trades, final = _simulate(closes, strategy, initial_balance, trade_pct)
        results.append(BacktestResult(
            symbol=symbol,
            strategy=strategy_name,
            interval=interval,
            periods=len(closes),
            start_price=closes[0],
            end_price=closes[-1],
            initial_balance=initial_balance,
            final_balance=final,
            trades=trades,
        ))

    _print_results(results, interval)
    return results


def _pnl_text(value: float, suffix: str = "") -> Text:
    color = "green" if value >= 0 else "red"
    sign = "+" if value >= 0 else ""
    return Text(f"{sign}{value:.2f}{suffix}", style=color)


def _print_results(results: list[BacktestResult], interval: str):
    console.print()

    summary = Table(title="Backtest Resultaten", box=box.ROUNDED, show_lines=True)
    summary.add_column("Coin", style="bold", width=10)
    summary.add_column("Trades", justify="right", width=8)
    summary.add_column("Winst %\n(bot)", justify="right", width=12)
    summary.add_column("Winst %\n(buy & hold)", justify="right", width=14)
    summary.add_column("Win rate", justify="right", width=10)
    summary.add_column("Eindkapitaal", justify="right", width=14)

    for r in results:
        bh_text = _pnl_text(r.buy_and_hold_pct, "%")
        bot_text = _pnl_text(r.pnl_pct, "%")
        total_sells = r.wins + r.losses
        win_rate_str = f"{r.win_rate:.0f}% ({r.wins}W/{r.losses}V)" if total_sells else "–"

        summary.add_row(
            r.symbol.replace("USDT", ""),
            str(len([t for t in r.trades if t["type"] == "BUY"])),
            bot_text,
            bh_text,
            win_rate_str,
            Text(f"€{r.final_balance:.2f}", style="bold"),
        )

    console.print(summary)

    legend = (
        "[dim]• Bot-winst: wat de strategie had verdiend op basis van historische data\n"
        "• Buy & hold: wat je had verdiend door gewoon vast te houden\n"
        "• Win rate: percentage winstgevende verkopen\n"
        "• Let op: verleden prestaties zijn geen garantie voor de toekomst![/dim]"
    )
    console.print(Panel(legend, title="Uitleg", border_style="dim"))
