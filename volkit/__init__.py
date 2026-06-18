"""volkit — dependency-free equity risk/return analytics from a price series.

Daily returns, annualized volatility, Sharpe ratio, maximum drawdown, and CAGR.
"""
from .metrics import (
    simple_returns,
    log_returns,
    annualized_volatility,
    sharpe_ratio,
    max_drawdown,
    cagr,
    summary,
)

__all__ = [
    "simple_returns",
    "log_returns",
    "annualized_volatility",
    "sharpe_ratio",
    "max_drawdown",
    "cagr",
    "summary",
]
