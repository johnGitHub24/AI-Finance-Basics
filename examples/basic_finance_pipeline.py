"""
AI Finance Basics - OOP 練習範本
--------------------------------
透過物件導向的方式示範：
1. 讀取多種資料來源（CSV / Excel / JSON / API）
2. 計算技術指標與報酬率
3. 視覺化趨勢圖與報酬分佈
4. 輸出 Markdown 報表

執行：
    python examples/basic_finance_pipeline.py --source api --ticker 2330.TW
    python examples/basic_finance_pipeline.py --source csv
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

try:
    import yfinance as yf
except ImportError:  # pragma: no cover - optional
    yf = None


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "examples" / "data"
REPORT_DIR = BASE_DIR / "reports"


def ensure_excel_from_csv():
    """若沒有 sample Excel，從 CSV 轉檔生成。"""
    xlsx_path = DATA_DIR / "sample_prices.xlsx"
    if xlsx_path.exists():
        return
    csv_path = DATA_DIR / "sample_prices.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)  # 讀取原始 CSV
        xlsx_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_excel(xlsx_path, index=False)  # 轉存為 Excel


@dataclass
class DataLoader:
    data_dir: Path

    def load(self, source: str, ticker: Optional[str] = None) -> pd.DataFrame:
        """統一入口，依來源讀取資料。"""
        source = source.lower()
        if source == "csv":
            return self._load_csv(self.data_dir / "sample_prices.csv")
        if source == "excel":
            ensure_excel_from_csv()
            return self._load_excel(self.data_dir / "sample_prices.xlsx")
        if source == "json":
            return self._load_json(self.data_dir / "sample_prices.json")
        if source == "api":
            if not ticker:
                raise ValueError("使用 API 時需指定 --ticker")
            return self._load_api(ticker)
        raise ValueError(f"未知的來源：{source}")

    def _postprocess(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"])  # 將字串轉日期
            df = df.sort_values("date")              # 依日期排序
            df.set_index("date", inplace=True)       # 設成索引以便畫圖
        return df

    def _load_csv(self, path: Path) -> pd.DataFrame:
        df = pd.read_csv(path)  # 直接讀取 CSV
        return self._postprocess(df)

    def _load_excel(self, path: Path) -> pd.DataFrame:
        df = pd.read_excel(path)  # pandas 讀取 Excel
        return self._postprocess(df)

    def _load_json(self, path: Path) -> pd.DataFrame:
        records = json.loads(path.read_text(encoding="utf-8"))
        df = pd.DataFrame(records)  # JSON 轉 DataFrame
        return self._postprocess(df)

    def _load_api(self, ticker: str) -> pd.DataFrame:
        if yf is None:
            raise RuntimeError("尚未安裝 yfinance，請 pip install yfinance")
        data = yf.download(ticker, period="1y", progress=False)
        df = data.reset_index()[["Date", "Open", "High", "Low", "Close", "Volume"]]
        df.columns = ["date", "open", "high", "low", "close", "volume"]
        return self._postprocess(df)


class FinanceAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def enrich(self) -> pd.DataFrame:
        """
        加上技術指標：
        - 日報酬率
        - 5/20 日移動平均
        - 20 日年化波動
        """
        df = self.df
        df["daily_return"] = df["close"].pct_change()  # 日報酬率
        for window in (5, 20):
            df[f"ma_{window}"] = df["close"].rolling(window).mean()  # 移動平均
        df["volatility_20"] = df["daily_return"].rolling(20).std() * (252**0.5)  # 年化波動
        # 僅移除無法計算報酬的首列，避免全部資料被 rolling NA 掉
        df = df.dropna(subset=["daily_return"])
        self.df = df
        return df

    def add_moving_average_crossover_signal(self, short_window: int = 20, long_window: int = 50) -> pd.DataFrame:
        """
        新增均線交叉訊號：
        - Signal = 1 (買入): 短期均線 > 長期均線
        - Signal = -1 (賣出): 短期均線 < 長期均線
        - Signal = 0: 其他
        """
        df = self.df
        # 確保均線已計算
        if f"ma_{short_window}" not in df.columns:
            df[f"ma_{short_window}"] = df["close"].rolling(short_window).mean()
        if f"ma_{long_window}" not in df.columns:
            df[f"ma_{long_window}"] = df["close"].rolling(long_window).mean()

        # 計算訊號
        df["signal"] = 0
        df.loc[df[f"ma_{short_window}"] > df[f"ma_{long_window}"], "signal"] = 1
        df.loc[df[f"ma_{short_window}"] < df[f"ma_{long_window}"], "signal"] = -1
        
        self.df = df
        return df

    def add_rsi_signal(self, window: int = 14, lower: int = 30, upper: int = 70) -> pd.DataFrame:
        """
        新增 RSI 訊號 (相對強弱指標)：
        - RSI < lower (30): 超賣 -> 買入 (1)
        - RSI > upper (70): 超買 -> 賣出 (-1)
        """
        df = self.df
        delta = df["close"].diff()
        
        # 分離漲跌
        gain = (delta.where(delta > 0, 0)).fillna(0)
        loss = (-delta.where(delta < 0, 0)).fillna(0)

        # 計算平均漲跌 (簡單移動平均)
        avg_gain = gain.rolling(window=window).mean()
        avg_loss = loss.rolling(window=window).mean()

        # 計算 RS 與 RSI
        rs = avg_gain / avg_loss
        df["rsi"] = 100 - (100 / (1 + rs))
        
        # 產生訊號
        df["rsi_signal"] = 0
        df.loc[df["rsi"] < lower, "rsi_signal"] = 1
        df.loc[df["rsi"] > upper, "rsi_signal"] = -1
        
        self.df = df
        return df

    def summary(self) -> Dict[str, float]:
        df = self.df
        if df.empty:
            raise ValueError("資料不足，無法產生摘要。請確認來源或期間。")
        latest = df.iloc[-1]
        return {
            "last_date": df.index[-1].date().isoformat(),
            "last_close": round(latest["close"], 2),
            "mean_return": round(df["daily_return"].mean(), 4),
            "std_return": round(df["daily_return"].std(), 4),
            "volatility_20": round(latest["volatility_20"], 4)
            if pd.notna(latest.get("volatility_20"))
            else None,
            "signal": int(latest.get("signal", 0)),
            "rsi": round(latest.get("rsi", 0), 2) if pd.notna(latest.get("rsi")) else None,
            "rsi_signal": int(latest.get("rsi_signal", 0)),
        }


class Visualizer:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        sns.set_style("whitegrid")

    def plot_price(self, df: pd.DataFrame, filename: str) -> Path:
        fig, ax = plt.subplots(figsize=(8, 4))  # 建立圖表物件
        df["close"].plot(ax=ax, label="Close")  # 收盤價折線
        if "ma_5" in df.columns:
            df["ma_5"].plot(ax=ax, label="MA5")
        if "ma_20" in df.columns:
            df["ma_20"].plot(ax=ax, label="MA20")
        ax.set_title("Price & Moving Averages")
        ax.legend()
        ax.set_xlabel("Date")
        ax.set_ylabel("Price")
        path = self.output_dir / filename
        fig.tight_layout()
        fig.savefig(path)
        plt.close(fig)
        return path

    def plot_return_dist(self, df: pd.DataFrame, filename: str) -> Path:
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.histplot(df["daily_return"].dropna(), bins=30, kde=True, ax=ax)  # 直方圖 + KDE
        ax.set_title("Daily Return Distribution")
        ax.set_xlabel("Return")
        path = self.output_dir / filename
        fig.tight_layout()
        fig.savefig(path)
        plt.close(fig)
        return path


class ReportGenerator:
    def __init__(self, report_dir: Path):
        self.report_dir = report_dir
        self.report_dir.mkdir(parents=True, exist_ok=True)

    def build(self, summary: Dict[str, float], charts: Dict[str, Path], source: str) -> Path:
        lines = [
            f"# 金融資料分析報告 ({datetime.now():%Y-%m-%d %H:%M})",
            "",
            f"- 資料來源：{source}",
            f"- 最新日期：{summary['last_date']}",
            f"- 收盤價：{summary['last_close']}",
            f"- 平均日報酬：{summary['mean_return']}",
            f"- 報酬標準差：{summary['std_return']}",
        ]
        if summary.get("volatility_20") is not None:
            lines.append(f"- 20 日年化波動：{summary['volatility_20']}")
        
        signal_map = {1: "買入", -1: "賣出", 0: "觀望"}
        signal_str = signal_map.get(summary.get("signal", 0), "觀望")
        lines.append(f"- 最新訊號 (均線)：{signal_str}")
        
        if summary.get("rsi") is not None:
            lines.append(f"- RSI (14)：{summary['rsi']}")
            rsi_signal_str = signal_map.get(summary.get("rsi_signal", 0), "觀望")
            lines.append(f"- RSI 訊號：{rsi_signal_str}")
        
        lines.append("")
        for label, path in charts.items():
            rel = path.relative_to(self.report_dir.parent)  # 轉為相對路徑方便 Markdown 顯示
            lines.append(f"![{label}]({rel.as_posix()})")
            lines.append("")
        output = self.report_dir / "performance_report.md"
        output.write_text("\n".join(lines), encoding="utf-8")
        return output


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Finance Basics Pipeline")
    parser.add_argument("--source", default="csv", choices=["csv", "excel", "json", "api"],
                        help="資料來源")
    parser.add_argument("--ticker", default="2330.TW", help="API 模式下的股票代碼")
    parser.add_argument("--output-dir", default=(BASE_DIR / "reports" / "charts"),
                        help="圖檔輸出位置")
    return parser.parse_args()


def main():
    args = parse_args()
    loader = DataLoader(DATA_DIR)
    df = loader.load(args.source, args.ticker)  # 依來源載入資料

    analyzer = FinanceAnalyzer(df)
    enriched = analyzer.enrich()   # 增加指標
    
    # 新增策略訊號計算
    enriched = analyzer.add_moving_average_crossover_signal()
    enriched = analyzer.add_rsi_signal()
    
    summary = analyzer.summary()   # 產出摘要

    visualizer = Visualizer(Path(args.output_dir))
    chart_price = visualizer.plot_price(enriched, "price_ma.png")
    chart_return = visualizer.plot_return_dist(enriched, "return_hist.png")

    charts = {"價格走勢": chart_price, "報酬分佈": chart_return}
    report = ReportGenerator(REPORT_DIR).build(summary, charts, args.source)

    print(f"資料筆數：{len(enriched)}")
    print("摘要：", summary)
    
    # 顯示最新訊號
    latest_signal = enriched["signal"].iloc[-1]
    signal_str = "買入" if latest_signal == 1 else "賣出" if latest_signal == -1 else "觀望"
    print(f"均線訊號：{signal_str} ({latest_signal})")
    
    latest_rsi = enriched["rsi"].iloc[-1]
    latest_rsi_signal = enriched["rsi_signal"].iloc[-1]
    rsi_str = "買入" if latest_rsi_signal == 1 else "賣出" if latest_rsi_signal == -1 else "觀望"
    print(f"RSI 訊號：{rsi_str} (數值: {latest_rsi:.2f})")
    
    print(f"圖檔輸出：{chart_price}, {chart_return}")
    print(f"報告產生：{report}")


if __name__ == "__main__":
    main()

