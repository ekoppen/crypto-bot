"""Handelsstrategieën die BUY/SELL/HOLD signalen genereren."""

from dataclasses import dataclass
from enum import Enum

from . import indicators


class Signal(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


@dataclass
class Verdict:
    signal: Signal
    reason: str
    rsi_value: float | None = None
    fast_sma: float | None = None
    slow_sma: float | None = None


class RSIStrategy:
    """Koop als RSI < oversold, verkoop als RSI > overbought."""

    def __init__(self, period: int = 14, oversold: float = 30, overbought: float = 70):
        self.period = period
        self.oversold = oversold
        self.overbought = overbought

    def evaluate(self, closes: list[float]) -> Verdict:
        val = indicators.rsi(closes, self.period)
        if val < self.oversold:
            return Verdict(Signal.BUY, f"RSI {val:.1f} < {self.oversold} (oversold)", rsi_value=val)
        if val > self.overbought:
            return Verdict(Signal.SELL, f"RSI {val:.1f} > {self.overbought} (overbought)", rsi_value=val)
        return Verdict(Signal.HOLD, f"RSI {val:.1f} (neutraal)", rsi_value=val)


class SMAStrategy:
    """Koop als snelle SMA de langzame kruist (golden cross), verkoop bij death cross."""

    def __init__(self, fast: int = 20, slow: int = 50):
        self.fast = fast
        self.slow = slow

    def evaluate(self, closes: list[float]) -> Verdict:
        fast_now = indicators.sma(closes, self.fast)
        slow_now = indicators.sma(closes, self.slow)
        fast_prev = indicators.sma(closes[:-1], self.fast)
        slow_prev = indicators.sma(closes[:-1], self.slow)

        crossed_up = fast_prev <= slow_prev and fast_now > slow_now
        crossed_down = fast_prev >= slow_prev and fast_now < slow_now

        if crossed_up:
            return Verdict(Signal.BUY, f"Golden cross: SMA{self.fast} kruiste SMA{self.slow} omhoog",
                           fast_sma=fast_now, slow_sma=slow_now)
        if crossed_down:
            return Verdict(Signal.SELL, f"Death cross: SMA{self.fast} kruiste SMA{self.slow} omlaag",
                           fast_sma=fast_now, slow_sma=slow_now)
        trend = "stijgend" if fast_now > slow_now else "dalend"
        return Verdict(Signal.HOLD, f"Trend {trend}: SMA{self.fast}={fast_now:.2f} vs SMA{self.slow}={slow_now:.2f}",
                       fast_sma=fast_now, slow_sma=slow_now)


class CombinedStrategy:
    """Combineert RSI en SMA: beide moeten het eens zijn voor een signaal."""

    def __init__(self, rsi_period=14, oversold=35, overbought=65, fast=20, slow=50):
        self.rsi = RSIStrategy(rsi_period, oversold, overbought)
        self.sma = SMAStrategy(fast, slow)

    def evaluate(self, closes: list[float]) -> Verdict:
        r = self.rsi.evaluate(closes)
        s = self.sma.evaluate(closes)

        if r.signal == Signal.BUY and s.signal in (Signal.BUY, Signal.HOLD):
            return Verdict(Signal.BUY, f"{r.reason} + {s.reason}", rsi_value=r.rsi_value,
                           fast_sma=s.fast_sma, slow_sma=s.slow_sma)
        if r.signal == Signal.SELL and s.signal in (Signal.SELL, Signal.HOLD):
            return Verdict(Signal.SELL, f"{r.reason} + {s.reason}", rsi_value=r.rsi_value,
                           fast_sma=s.fast_sma, slow_sma=s.slow_sma)
        return Verdict(Signal.HOLD, f"Geen consensus: RSI={r.signal.value}, SMA={s.signal.value}",
                       rsi_value=r.rsi_value, fast_sma=s.fast_sma, slow_sma=s.slow_sma)


STRATEGIES = {
    "rsi": lambda cfg: RSIStrategy(cfg["rsi_period"], cfg["rsi_oversold"], cfg["rsi_overbought"]),
    "sma": lambda cfg: SMAStrategy(cfg["sma_fast"], cfg["sma_slow"]),
    "combined": lambda cfg: CombinedStrategy(
        cfg["rsi_period"], cfg["rsi_oversold"], cfg["rsi_overbought"],
        cfg["sma_fast"], cfg["sma_slow"]
    ),
}
