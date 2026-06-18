"""Risk/return metrics over a series of closing prices.

Prices are an ordered list (oldest first). ``periods_per_year`` defaults to 252
(U.S. trading days) for annualization; use 12 for monthly or 52 for weekly data.
"""
from __future__ import annotations

import math
from typing import Dict, List, Sequence


def _validate(prices: Sequence[float]) -> None:
    if len(prices) < 2:
        raise ValueError("need at least two prices")
    if any(p <= 0 for p in prices):
        raise ValueError("prices must be positive")


def simple_returns(prices: Sequence[float]) -> List[float]:
    """Period-over-period simple returns: ``p[t]/p[t-1] - 1``."""
    _validate(prices)
    return [prices[i] / prices[i - 1] - 1.0 for i in range(1, len(prices))]


def log_returns(prices: Sequence[float]) -> List[float]:
    """Continuously compounded (log) returns: ``ln(p[t]/p[t-1])``."""
    _validate(prices)
    return [math.log(prices[i] / prices[i - 1]) for i in range(1, len(prices))]


def _stdev(values: Sequence[float]) -> float:
    """Sample standard deviation (ddof=1)."""
    n = len(values)
    if n < 2:
        return 0.0
    mean = sum(values) / n
    var = sum((v - mean) ** 2 for v in values) / (n - 1)
    return math.sqrt(var)


def annualized_volatility(prices: Sequence[float], periods_per_year: int = 252) -> float:
    """Annualized standard deviation of simple returns."""
    rets = simple_returns(prices)
    return _stdev(rets) * math.sqrt(periods_per_year)


def sharpe_ratio(
    prices: Sequence[float],
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    """Annualized Sharpe ratio.

    *risk_free_rate* is the annual risk-free rate (decimal); it is converted to
    a per-period rate and subtracted from each return. Returns 0.0 when returns
    have no variance.
    """
    rets = simple_returns(prices)
    rf_period = risk_free_rate / periods_per_year
    excess = [r - rf_period for r in rets]
    sd = _stdev(excess)
    if sd == 0:
        return 0.0
    mean_excess = sum(excess) / len(excess)
    return (mean_excess / sd) * math.sqrt(periods_per_year)


def max_drawdown(prices: Sequence[float]) -> float:
    """Largest peak-to-trough decline as a negative fraction (e.g. -0.35)."""
    _validate(prices)
    peak = prices[0]
    worst = 0.0
    for p in prices:
        peak = max(peak, p)
        drawdown = p / peak - 1.0
        worst = min(worst, drawdown)
    return worst


def cagr(prices: Sequence[float], periods_per_year: int = 252) -> float:
    """Compound annual growth rate implied by first/last price and length."""
    _validate(prices)
    n_periods = len(prices) - 1
    years = n_periods / periods_per_year
    if years <= 0:
        raise ValueError("series too short to annualize")
    return (prices[-1] / prices[0]) ** (1.0 / years) - 1.0


def summary(
    prices: Sequence[float],
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> Dict[str, float]:
    """All metrics in one dict (plus total cumulative return)."""
    return {
        "observations": len(prices),
        "total_return": prices[-1] / prices[0] - 1.0,
        "cagr": cagr(prices, periods_per_year),
        "annualized_volatility": annualized_volatility(prices, periods_per_year),
        "sharpe_ratio": sharpe_ratio(prices, risk_free_rate, periods_per_year),
        "max_drawdown": max_drawdown(prices),
    }
