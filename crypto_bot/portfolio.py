"""Paper trading portfolio — simuleert trades met virtueel geld."""

import json
from datetime import datetime
from pathlib import Path


class Portfolio:
    def __init__(self, initial_balance: float = 100.0, state_file: str = "portfolio.json"):
        self.state_file = Path(state_file)
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.holdings: dict[str, float] = {}
        self.avg_buy_price: dict[str, float] = {}
        self.trades: list[dict] = []
        self._load()

    def _load(self):
        if self.state_file.exists():
            data = json.loads(self.state_file.read_text())
            self.initial_balance = data["initial_balance"]
            self.balance = data["balance"]
            self.holdings = data["holdings"]
            self.avg_buy_price = data["avg_buy_price"]
            self.trades = data["trades"]

    def save(self):
        self.state_file.write_text(json.dumps({
            "initial_balance": self.initial_balance,
            "balance": self.balance,
            "holdings": self.holdings,
            "avg_buy_price": self.avg_buy_price,
            "trades": self.trades,
        }, indent=2))

    def buy(self, symbol: str, price: float, usdt_amount: float) -> bool:
        if usdt_amount > self.balance or usdt_amount < 1:
            return False
        quantity = usdt_amount / price
        existing = self.holdings.get(symbol, 0.0)
        existing_cost = existing * self.avg_buy_price.get(symbol, 0.0)
        new_total = existing + quantity
        self.avg_buy_price[symbol] = (existing_cost + usdt_amount) / new_total
        self.holdings[symbol] = new_total
        self.balance -= usdt_amount
        self.trades.append({
            "time": datetime.now().isoformat(timespec="seconds"),
            "type": "BUY",
            "symbol": symbol,
            "price": price,
            "quantity": quantity,
            "usdt": usdt_amount,
        })
        self.save()
        return True

    def sell(self, symbol: str, price: float, fraction: float = 1.0) -> bool:
        qty = self.holdings.get(symbol, 0.0)
        if qty <= 0:
            return False
        sell_qty = qty * fraction
        revenue = sell_qty * price
        self.holdings[symbol] = qty - sell_qty
        if self.holdings[symbol] < 1e-10:
            del self.holdings[symbol]
            del self.avg_buy_price[symbol]
        self.balance += revenue
        self.trades.append({
            "time": datetime.now().isoformat(timespec="seconds"),
            "type": "SELL",
            "symbol": symbol,
            "price": price,
            "quantity": sell_qty,
            "usdt": revenue,
        })
        self.save()
        return True

    def total_value(self, prices: dict[str, float]) -> float:
        return self.balance + sum(
            qty * prices.get(sym, 0) for sym, qty in self.holdings.items()
        )

    def pnl(self, prices: dict[str, float]) -> float:
        return self.total_value(prices) - self.initial_balance

    def pnl_pct(self, prices: dict[str, float]) -> float:
        return self.pnl(prices) / self.initial_balance * 100

    def unrealized_pnl(self, symbol: str, current_price: float) -> float:
        if symbol not in self.holdings:
            return 0.0
        cost = self.holdings[symbol] * self.avg_buy_price[symbol]
        value = self.holdings[symbol] * current_price
        return value - cost

    def reset(self):
        self.balance = self.initial_balance
        self.holdings = {}
        self.avg_buy_price = {}
        self.trades = []
        self.save()
