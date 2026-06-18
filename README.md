# Stock Volatility Analyzer

[![tests](https://github.com/ayondey47/stock-volatility-analyzer/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/stock-volatility-analyzer/actions/workflows/tests.yml)

A dependency-free risk/return analyzer for an equity price series: **simple &
log returns**, **annualized volatility**, **Sharpe ratio**, **maximum
drawdown**, and **CAGR** — the core numbers for sizing a position or comparing
two holdings on a risk-adjusted basis.

## Install

Python 3.10+ standard library only (no pandas/numpy).

```bash
git clone https://github.com/ayondey47/stock-volatility-analyzer.git
cd stock-volatility-analyzer
```

## Usage

CSV of closing prices, oldest first — a single column or a named column.

```bash
python cli.py prices.csv --column close --risk-free 0.04
```

```
Observations:           252
Total return:              18.40%
CAGR:                      18.62%
Annualized volatility:     21.07%
Sharpe ratio:               0.71
Max drawdown:             -12.95%
```

Use `--periods 12` for monthly data or `52` for weekly (default `252` daily).

## Library use

```python
from volkit import summary, annualized_volatility, max_drawdown

prices = [100, 102, 101, 103, 105, 104]
summary(prices, risk_free_rate=0.04)
# {'observations': 6, 'total_return': 0.04, 'cagr': ...,
#  'annualized_volatility': ..., 'sharpe_ratio': ..., 'max_drawdown': ...}

annualized_volatility(prices, periods_per_year=252)
max_drawdown([100, 80, 60, 90])   # -0.40
```

Volatility and Sharpe annualize by √(periods). Max drawdown is measured against
the running peak, so a recovery above an old high resets the reference. All
functions raise `ValueError` on non-positive prices or a too-short series.

## Tests

```bash
python -m pytest
```

15 tests cover known return/volatility/drawdown values, the running-peak
drawdown behaviour, CAGR on a series engineered to double in exactly one year,
Sharpe sign and its decrease as the risk-free rate rises, and input validation.

## License

MIT — see [LICENSE](LICENSE).
