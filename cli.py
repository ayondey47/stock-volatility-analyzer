#!/usr/bin/env python3
"""Command-line interface for volkit.

    python cli.py prices.csv
    python cli.py prices.csv --column close --risk-free 0.04 --periods 252

The CSV may be a single column of prices, or have a header — pass --column to
pick a named column (default: last column).
"""
import argparse
import csv

from volkit import summary


def _read_prices(path: str, column: str | None):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        raise ValueError("empty file")

    header = rows[0]
    has_header = any(not _is_float(c) for c in header)
    idx = -1
    if column is not None:
        if not has_header or column not in header:
            raise ValueError(f"column {column!r} not found")
        idx = header.index(column)

    data_rows = rows[1:] if has_header else rows
    prices = []
    for row in data_rows:
        if not row:
            continue
        cell = row[idx].replace(",", "").strip()
        if cell:
            prices.append(float(cell))
    return prices


def _is_float(s: str) -> bool:
    try:
        float(s.replace(",", "").strip())
        return True
    except ValueError:
        return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Equity risk/return analytics.")
    parser.add_argument("csv", help="CSV of closing prices (oldest first)")
    parser.add_argument("--column", default=None, help="price column name")
    parser.add_argument("--risk-free", type=float, default=0.0,
                        help="annual risk-free rate, e.g. 0.04")
    parser.add_argument("--periods", type=int, default=252,
                        help="periods per year (252 daily, 12 monthly)")
    args = parser.parse_args(argv)

    prices = _read_prices(args.csv, args.column)
    s = summary(prices, args.risk_free, args.periods)

    print(f"Observations:           {s['observations']}")
    print(f"Total return:           {s['total_return'] * 100:>8.2f}%")
    print(f"CAGR:                   {s['cagr'] * 100:>8.2f}%")
    print(f"Annualized volatility:  {s['annualized_volatility'] * 100:>8.2f}%")
    print(f"Sharpe ratio:           {s['sharpe_ratio']:>8.2f}")
    print(f"Max drawdown:           {s['max_drawdown'] * 100:>8.2f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
