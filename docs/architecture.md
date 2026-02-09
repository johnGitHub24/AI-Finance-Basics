## AI Finance Basics - OOP 架構

```mermaid
flowchart LR
    subgraph Pipeline
        A[CLI 參數<br/>parse_args] --> B(DataLoader<br/>CSV/Excel/JSON/API)
        B --> C(FinanceAnalyzer<br/>報酬/移動平均/波動)
        C --> D(Visualizer<br/>matplotlib/seaborn)
        D --> E(ReportGenerator<br/>Markdown 報表)
    end
    B -->|DataFrame| C
    C -->|摘要| E
    D -->|圖檔路徑| E
```

```mermaid
classDiagram
    class DataLoader {
        +load(source, ticker)
        -_load_csv(path)
        -_load_excel(path)
        -_load_json(path)
        -_load_api(ticker)
    }
    class FinanceAnalyzer {
        +enrich()
        +summary()
    }
    class Visualizer {
        +plot_price(df, filename)
        +plot_return_dist(df, filename)
    }
    class ReportGenerator {
        +build(summary, charts, source)
    }
    DataLoader --> FinanceAnalyzer : DataFrame
    FinanceAnalyzer --> Visualizer : Enriched DF
    Visualizer --> ReportGenerator : 圖檔路徑
    FinanceAnalyzer --> ReportGenerator : 摘要
```


