"""Technische indicatoren: RSI, SMA, Bollinger Bands."""

import numpy as np


def rsi(closes: list[float], period: int = 14) -> float:
    if len(closes) < period + 1:
        return 50.0
    arr = np.array(closes, dtype=float)
    deltas = np.diff(arr)
    gains = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)
    avg_gain = np.mean(gains[-period:])
    avg_loss = np.mean(losses[-period:])
    if avg_loss == 0:
        return 100.0
    return 100.0 - (100.0 / (1.0 + avg_gain / avg_loss))


def sma(closes: list[float], period: int) -> float:
    if len(closes) < period:
        return float(closes[-1])
    return float(np.mean(closes[-period:]))


def bollinger(closes: list[float], period: int = 20, std_dev: float = 2.0) -> tuple[float, float, float]:
    """Returns (upper, middle, lower) Bollinger Bands."""
    if len(closes) < period:
        mid = float(closes[-1])
        return mid, mid, mid
    window = np.array(closes[-period:], dtype=float)
    mid = float(np.mean(window))
    std = float(np.std(window))
    return mid + std_dev * std, mid, mid - std_dev * std
