import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv

from core.data_engine import DataEngine
from core.registry import ComponentRegistry

# Load environment variables
load_dotenv()


# ==========================================
# 1. Plugin Definitions (Later move to plugins/ analyzers.py & visualizers.py)
# ==========================================

def calc_roe(df: pd.DataFrame) -> pd.DataFrame:
    """Calculates Return on Equity (ROE)."""
    # Vectorized division using MultiIndex wide table
    roe = df['n_income'] / df['total_hldr_eqy_exc_min_int']
    return pd.DataFrame({'roe': roe})


def plot_overview(df: pd.DataFrame, title: str = "Financial Overview") -> None:
    """Plots Revenue (Line) and ROE (Line) for the given stocks."""
    fig, ax1 = plt.subplots(figsize=(10, 6))
    ax2 = ax1.twinx()

    ts_codes = df.index.get_level_values('ts_code').unique()

    for code in ts_codes:
        stock_data = df.xs(code, level='ts_code')

        # Plot Revenue in 100 Million RMB
        ax1.plot(stock_data.index, stock_data['total_revenue'] / 1e8,
                 marker='o', label=f'{code} Revenue')

        # Plot ROE as a percentage
        if 'roe' in stock_data.columns:
            ax2.plot(stock_data.index, stock_data['roe'] * 100,
                     marker='s', linestyle='--', label=f'{code} ROE')

    ax1.set_xlabel('Year')
    ax1.set_ylabel('Total Revenue (100M RMB)')
    ax2.set_ylabel('ROE (%)')
    ax1.set_title(title)

    lines_1, labels_1 = ax1.get_legend_handles_labels()
    lines_2, labels_2 = ax2.get_legend_handles_labels()
    ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper left')

    plt.grid(True, alpha=0.3)
    plt.show()


# ==========================================
# 2. Main Execution Pipeline
# ==========================================
if __name__ == "__main__":
    # 1. Initialize Engine with the cache directory
    engine = DataEngine(cache_dir="./raw_data")
    registry = ComponentRegistry()

    # 2. Register Plugins
    registry.register_analyzer('ROE', calc_roe)
    registry.register_chart('Overview', plot_overview)

    # Let's compare Wuliangye (000858.SZ) and Moutai (600519.SH)
    target_stocks = ['000858.SZ', '600519.SH']

    print(f"1. Building payload for {target_stocks}...")

    # --- CACHE TESTING ---
    # Tip: Set force_download=True the FIRST time to fetch and save the CSVs.
    # Then set it to False to see how instantly the payload is built from local files.
    payload = engine.build_payload(ts_codes=target_stocks, force_download=True)

    print(payload)

    if payload.is_empty():
        print("No data loaded. Check your token, network, or cache directory.")
    else:
        print("2. Running analysis (Calculating ROE)...")
        registry.run_analysis(payload, 'ROE')

        print("3. Generating visualization...")
        registry.draw_chart(payload, 'Overview', title="Moutai vs Wuliangye Fundamental Comparison")

        print("\n--- Pipeline Finished ---")
        print("Preview of the MultiIndex Data Cube (Bottom 5 rows):")
        print(payload.data[['total_revenue', 'roe']].tail())
