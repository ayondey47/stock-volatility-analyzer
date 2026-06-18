import math

import pytest

from volkit import (
    simple_returns,
    log_returns,
    annualized_volatility,
    sharpe_ratio,
    max_drawdown,
    cagr,
    summary,
)


def test_simple_returns():
    assert simple_returns([100, 110, 99]) == pytest.approx([0.10, -0.10])


def test_log_returns():
    r = log_returns([100, 110])
    assert r[0] == pytest.approx(math.log(1.1))


def test_returns_need_two_prices():
    with pytest.raises(ValueError):
        simple_returns([100])


def test_returns_reject_nonpositive():
    with pytest.raises(ValueError):
        simple_returns([100, 0, 50])


def test_zero_volatility_for_flat_prices():
    assert annualized_volatility([100, 100, 100, 100]) == 0.0


def test_volatility_scales_with_sqrt_periods():
    prices = [100, 101, 100, 102, 101, 103]
    daily_sd_annualized = annualized_volatility(prices, periods_per_year=252)
    weekly = annualized_volatility(prices, periods_per_year=52)
    # Same return series, fewer periods => smaller annualization factor.
    assert daily_sd_annualized > weekly


def test_max_drawdown_simple():
    # Peak 100, trough 60 => -40%.
    assert max_drawdown([100, 80, 60, 90]) == pytest.approx(-0.40)


def test_max_drawdown_no_decline():
    assert max_drawdown([100, 110, 120]) == 0.0


def test_max_drawdown_uses_running_peak():
    # Recovers above old peak, then falls — drawdown measured from new peak.
    prices = [100, 50, 200, 100]  # second drawdown is 200->100 = -50%
    assert max_drawdown(prices) == pytest.approx(-0.50)


def test_cagr_doubling_in_one_year():
    # 253 daily prices => 252 periods => 1 year; price doubles.
    prices = [100 * (2 ** (i / 252)) for i in range(253)]
    assert cagr(prices, periods_per_year=252) == pytest.approx(1.0, abs=1e-6)


def test_cagr_flat():
    prices = [100] * 253
    assert cagr(prices) == pytest.approx(0.0)


def test_sharpe_zero_when_flat():
    assert sharpe_ratio([100, 100, 100]) == 0.0


def test_sharpe_positive_for_steady_gains():
    prices = [100 * 1.001 ** i for i in range(60)]  # steady up
    assert sharpe_ratio(prices) > 0


def test_sharpe_drops_with_higher_risk_free():
    prices = [100 * 1.001 ** i for i in range(60)]
    low = sharpe_ratio(prices, risk_free_rate=0.0)
    high = sharpe_ratio(prices, risk_free_rate=0.50)
    assert high < low


def test_summary_keys():
    prices = [100, 102, 101, 103, 105, 104]
    s = summary(prices)
    assert set(s) == {
        "observations", "total_return", "cagr",
        "annualized_volatility", "sharpe_ratio", "max_drawdown",
    }
    assert s["observations"] == 6
    assert s["total_return"] == pytest.approx(0.04)
