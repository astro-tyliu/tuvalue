# TuValue

A highly modular, pandas-driven pipeline for fetching, analyzing, and visualizing A-Share financial data. 

## Core Philosophy

TuValue is designed to avoid "spaghetti code" by strictly separating data ingestion, mathematical analysis, and visualization. It treats financial data as a multi-dimensional array, leveraging Pandas `MultiIndex` as a unified data bus.

The architecture is built on two principles:
1. **Single Source of Truth (`FinancialPayload`):** All financial statements are immediately merged into a single wide table with a `(ts_code, end_date)` index. 
2. **Plug-and-Play Registry:** New statistical indicators or chart types are added as independent plugins. The core engine never needs to be modified when expanding analytical capabilities.

## Directory Structure

```text
tuvalue/
├── .env                    # Environment variables (TUSHARE_TOKEN)
├── requirements.txt        # Dependencies
│
├── core/                   # The immutable central pipeline
│   ├── payload.py          # Data container & MultiIndex wide table
│   ├── data_engine.py      # Tushare ingestion and data alignment
│   └── registry.py         # Plugin manager for analyzers and charts
│
├── plugins/                # Extensible business logic
│   ├── analyzers.py        # Financial metrics calculations (ROE, YoY, etc.)
│   └── visualizers.py      # Matplotlib rendering functions
│
└── main.py                 # The user-facing orchestration script