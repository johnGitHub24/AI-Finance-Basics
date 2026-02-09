"""
簡易投組比較：一次下載多檔股票，輸出報酬統計表。
執行例：
    python examples/multi_ticker_comparison.py --tickers 2330.TW 2317.TW 0050.TW
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

try:
    import yfinance as yf
except ImportError:
    yf = None

OUT_DIR = Path(__file__).resolve().parents[1] / "reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Multi-ticker comparison")
    parser.add_argument("--tickers", nargs="+", default=["2330.TW", "2317.TW", "0050.TW"])
    parser.add_argument("--period", default="6mo")
    return parser.parse_args()


def fetch_prices(ticker: str, period: str) -> pd.Series:
    if yf is None:
        raise RuntimeError("請先 pip install yfinance")
    data = yf.download(ticker, period=period, progress=False)
    series = data["Adj Close"].rename(ticker)
    return series


def main():
    args = parse_args()
    prices = [fetch_prices(t, args.period) for t in args.tickers]
    df = pd.concat(prices, axis=1).dropna()
    returns = df.pct_change().dropna()

    summary = pd.DataFrame({
        "mean_return": returns.mean(),
        "std_return": returns.std(),
        "cumulative_return": (df.iloc[-1] / df.iloc[0] - 1)
    })
    summary = summary.sort_values("cumulative_return", ascending=False)

    output = OUT_DIR / "multi_ticker_summary.csv"
    summary.to_csv(output)
    print("比較結果：")
    print(summary)
    print(f"CSV 已輸出：{output}")


if __name__ == "__main__":
    main()


