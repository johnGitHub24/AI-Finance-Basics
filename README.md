# AI 金融學習範本：基礎階段

> 目標：透過 Python + 數據處理 + 視覺化，建立金融資料分析的入門基礎。此範本可在 Cursor/VSCode/Jupyter 中使用，包含「語法練習」「資料整理」「繪圖報表」三大面向。

---

## 1️⃣ 基礎階段重點

| 主題 | 說明 | 常用套件 |
| --- | --- | --- |
| Python 語法 | 變數、資料型態、條件、迴圈、函式、模組匯入 | 內建 `math`, `datetime`, `pathlib` |
| 數據處理 | 讀取 CSV / API、欄位清理、計算報酬率 | `pandas`, `numpy` |
| 視覺化 | 股價趨勢、移動平均、報表輸出 | `matplotlib`, `seaborn`, `plotly` |

---

## 2️⃣ 專案結構

```
AI-Finance-Basics/
├── README.md            # 學習指南
├── 規格書.md            # 需求與執行流程（Speckit + vibeCoding）
├── docs/
│   ├── architecture.html / .md
│   └── learning_plan.md
├── examples/
│   ├── basic_finance_pipeline.py
│   └── multi_ticker_comparison.py
└── reports/
    └── performance_report.md  (程式執行後產出)
```

---

## 3️⃣ 快速開始

```bash
cd AI-Finance-Basics
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt  # 或自行安裝下方套件
pip install pandas numpy matplotlib seaborn yfinance
python examples/basic_finance_pipeline.py --ticker 2330.TW
```

### CLI 範例
```bash
python examples/basic_finance_pipeline.py --source csv
python examples/basic_finance_pipeline.py --source excel
python examples/basic_finance_pipeline.py --source json
python examples/basic_finance_pipeline.py --source api --ticker 2330.TW
python examples/multi_ticker_comparison.py --tickers 2330.TW 2317.TW 0050.TW
```

執行後會：
- 讀取指定來源（CSV/Excel/JSON/API）
- 計算日報酬、移動平均線、20 日年化波動
- 以 matplotlib + seaborn 繪製趨勢圖與報酬分佈圖
- 產生 `reports/performance_report.md`，附帶圖檔與統計摘要

---

## 4️⃣ 範例程式重點

`examples/basic_finance_pipeline.py`

1. **資料取得 (`DataLoader`)**：使用物件導向封裝 CSV/Excel/JSON/API 讀取流程，示範 `pathlib` 與例外處理。
2. **數據處理 (`FinanceAnalyzer`)**：以 `pandas` 計算報酬率、移動平均、波動度，練習 `rolling`、`pct_change` 等語法。
3. **視覺化 (`Visualizer`)**：`matplotlib`/`seaborn` 畫出趨勢與報酬分佈，並將圖檔輸出到指定資料夾。
4. **報表輸出 (`ReportGenerator`)**：組 Markdown 檔案，附統計摘要與圖檔連結，可直接貼進報告。

`examples/multi_ticker_comparison.py`
- 一次下載多檔股票的調整收盤價。
- 計算平均報酬、波動、累積報酬，匯出 `reports/multi_ticker_summary.csv`。
- 適合展示「比較不同標的」的金融分析能力。

---

## 5️⃣ 延伸練習建議

- 加入 `plotly` 互動圖或 `streamlit` 即時儀表板
- 下載多檔股票並進行投組比較
- 串接 `talib`、`backtrader` 做策略回測
- 將報表自動寄送，或整合至 Slack/Line Bot
- 參考 `docs/architecture.html` 的 Mermaid OOP 流程圖，快速理解程式模組互動
- 查看 `docs/learning_plan.md`，了解 Speckit + vibeCoding 的學習/實作節奏
- 各模組應用場景：
  - **CLI/parse_args**：透過參數切換資料來源（CSV/Excel/JSON/API）與輸出位置，方便在 Cursor/命令列快速測試不同資料源。
  - **DataLoader**：封裝多種資料取得方式，適用於日後擴充新的檔案格式或 API（如金融資料、公司財報）。
  - **FinanceAnalyzer**：計算報酬率、移動平均、波動度，可用於策略回測或建立指標教學範例。
  - **Visualizer**：以 matplotlib/seaborn 產出趨勢與分佈圖，適合匯入報表或視覺化教學。
  - **ReportGenerator**：輸出 Markdown 報告，方便納入 Speckit 任務紀錄、內部文件或 vibeCoding 的示範。

---

如需加入進階章節（例如機器學習預測、PyTorch 金融時間序列），可在本範本基礎上新增資料夾與腳本。歡迎一起迭代！ ***

