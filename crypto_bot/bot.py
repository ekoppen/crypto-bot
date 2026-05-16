"""Hoofd-botlogica met terminal dashboard."""

import json
import time
from datetime import datetime
from pathlib import Path

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from . import client
from .portfolio import Portfolio
from .strategy import Signal, STRATEGIES

console = Console()

DEFAULT_CONFIG = {
    "initial_balance": 100.0,
    "trading_pairs": ["BTCUSDT", "ETHUSDT"],
    "strategy": "rsi",
    "interval": "1h",
    "rsi_period": 14,
    "rsi_oversold": 30,
    "rsi_overbought": 70,
    "sma_fast": 20,
    "sma_slow": 50,
    "trade_amount_pct": 0.25,
    "check_interval_minutes": 5,
}


def load_config(path: str = "bot_config.json") -> dict:
    cfg_path = Path(path)
    if cfg_path.exists():
        user = json.loads(cfg_path.read_text())
        return {**DEFAULT_CONFIG, **user}
    return DEFAULT_CONFIG.copy()


def _pnl_str(value: float, suffix: str = "") -> Text:
    color = "green" if value >= 0 else "red"
    sign = "+" if value >= 0 else ""
    return Text(f"{sign}{value:.2f}{suffix}", style=color)


def _run_cycle(portfolio: Portfolio, strategy, config: dict) -> tuple[dict, dict]:
    results = {}
    prices = {}

    for symbol in config["trading_pairs"]:
        try:
            klines = client.get_klines(symbol, config["interval"], limit=200)
            closes = [k["close"] for k in klines]
            price = closes[-1]
            prices[symbol] = price

            verdict = strategy.evaluate(closes)
            action = None

            if verdict.signal == Signal.BUY and portfolio.balance >= 10:
                amount = portfolio.balance * config["trade_amount_pct"]
                if portfolio.buy(symbol, price, amount):
                    action = f"Gekocht €{amount:.2f}"

            elif verdict.signal == Signal.SELL and symbol in portfolio.holdings:
                if portfolio.sell(symbol, price, fraction=1.0):
                    action = "Alles verkocht"

            results[symbol] = {
                "price": price,
                "verdict": verdict,
                "action": action,
            }
        except Exception as exc:
            results[symbol] = {"error": str(exc)}

    return results, prices


def _render(portfolio: Portfolio, results: dict, prices: dict, config: dict):
    console.clear()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = portfolio.total_value(prices)

    header = Text.assemble(
        ("  CRYPTO PAPER TRADING BOT  ", "bold white on blue"),
        ("  ", ""),
        (now, "dim"),
    )
    console.print(header)
    console.print()

    # Portfolio summary
    pf_table = Table(show_header=False, box=box.SIMPLE_HEAVY, padding=(0, 2))
    pf_table.add_column("Label", style="dim")
    pf_table.add_column("Waarde", justify="right")

    pf_table.add_row("Start kapitaal", f"€{portfolio.initial_balance:.2f}")
    pf_table.add_row("USDT saldo", f"€{portfolio.balance:.2f}")
    pf_table.add_row("Totale waarde", Text(f"€{total:.2f}", style="bold"))
    pf_table.add_row("Winst/Verlies (€)", _pnl_str(portfolio.pnl(prices), " €"))
    pf_table.add_row("Winst/Verlies (%)", _pnl_str(portfolio.pnl_pct(prices), "%"))
    pf_table.add_row("Totaal trades", str(len(portfolio.trades)))
    pf_table.add_row("Strategie", config["strategy"].upper())

    console.print(Panel(pf_table, title="[bold]Portfolio[/bold]", border_style="blue"))

    # Market signals
    mkt = Table(title="Marktsignalen", box=box.ROUNDED, show_lines=True)
    mkt.add_column("Coin", style="bold", width=8)
    mkt.add_column("Prijs", justify="right", width=14)
    mkt.add_column("Signaal", width=8)
    mkt.add_column("Redenering", min_width=30)
    mkt.add_column("Positie / Actie")

    for symbol, data in results.items():
        short = symbol.replace("USDT", "")
        if "error" in data:
            mkt.add_row(short, "-", "[red]FOUT[/red]", data["error"], "-")
            continue

        price = data["price"]
        sig = data["verdict"].signal
        sig_colors = {Signal.BUY: "bold green", Signal.SELL: "bold red", Signal.HOLD: "yellow"}
        sig_label = Text(sig.value, style=sig_colors[sig])

        holding_qty = portfolio.holdings.get(symbol, 0.0)
        if data["action"]:
            pos_str = Text(data["action"], style="cyan")
        elif holding_qty > 0:
            upnl = portfolio.unrealized_pnl(symbol, price)
            pos_str = Text.assemble(
                (f"€{holding_qty * price:.2f}", "white"),
                ("  ", ""),
                _pnl_str(upnl, " €"),
            )
        else:
            pos_str = Text("Geen positie", style="dim")

        mkt.add_row(short, f"${price:,.2f}", sig_label, data["verdict"].reason, pos_str)

    console.print(mkt)

    # Recent trades
    if portfolio.trades:
        tr = Table(title="Recente trades (laatste 8)", box=box.SIMPLE, show_lines=False)
        tr.add_column("Tijd", style="dim", width=19)
        tr.add_column("Type", width=6)
        tr.add_column("Coin", width=6)
        tr.add_column("Prijs", justify="right", width=14)
        tr.add_column("USDT", justify="right", width=10)

        for trade in portfolio.trades[-8:]:
            color = "green" if trade["type"] == "BUY" else "red"
            tr.add_row(
                trade["time"],
                Text(trade["type"], style=color),
                trade["symbol"].replace("USDT", ""),
                f"${trade['price']:,.2f}",
                f"€{trade['usdt']:.2f}",
            )
        console.print(tr)

    interval = config["check_interval_minutes"]
    console.print(f"\n[dim]Volgende check over {interval} min.  Druk op Ctrl+C om te stoppen.[/dim]\n")


def run(config_path: str = "bot_config.json"):
    config = load_config(config_path)
    portfolio = Portfolio(
        initial_balance=config["initial_balance"],
        state_file="portfolio.json",
    )
    strategy = STRATEGIES[config["strategy"]](config)

    console.print(f"[bold green]Bot gestart![/bold green]  Strategie: [yellow]{config['strategy'].upper()}[/yellow]  "
                  f"Pairs: {', '.join(config['trading_pairs'])}")
    console.print("[dim]Eerste marktdata ophalen...[/dim]")

    try:
        while True:
            results, prices = _run_cycle(portfolio, strategy, config)
            _render(portfolio, results, prices, config)
            time.sleep(config["check_interval_minutes"] * 60)
    except KeyboardInterrupt:
        console.print("\n[yellow]Bot gestopt. Portfolio opgeslagen in portfolio.json[/yellow]")
