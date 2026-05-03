import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv

from core.downloader import TushareDownloader
from core.data_engine import DataEngine
from core.registry import ComponentRegistry

plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# Load environment variables
load_dotenv()


# ==========================================
# 1. 插件定义区 (后续可移至 plugins 目录)
# ==========================================
def calc_roe(df: pd.DataFrame) -> pd.DataFrame:
    """计算净资产收益率 (ROE)"""
    roe = df['n_income'] / df['total_hldr_eqy_exc_min_int']
    return pd.DataFrame({'roe': roe})


def plot_overview(df: pd.DataFrame, title: str = "Financial Overview") -> None:
    """Plots Revenue (Line) and ROE (Line) for the given stocks within a specific time range."""
    fig, ax1 = plt.subplots(figsize=(10, 6))
    ax2 = ax1.twinx()

    # --- 1. 硬编码你想要的年份区间 ---
    start_year = 2010
    end_year = 2025
    # --------------------------------

    ts_codes = df.index.get_level_values('ts_code').unique()

    for code in ts_codes:
        stock_data = df.xs(code, level='ts_code')

        # --- 2. 核心改进：利用 loc 切片直接过滤指定年份 ---
        # 由于我们之前在 DataEngine 中做过 sort_index()，这里的切片会非常安全且高效
        stock_data = stock_data.loc[start_year:end_year]

        real_name = stock_data['name'].iloc[0]

        # 如果切片后该股票在指定年份没有数据，直接跳过画图，避免报错
        if stock_data.empty:
            continue

        # Plot Revenue in 100 Million RMB
        ax1.plot(stock_data.index, stock_data['total_revenue'] / 1e8,
                 marker='o', label=f'{real_name} 营业收入')

        # Plot ROE as a percentage
        if 'roe' in stock_data.columns:
            ax2.plot(stock_data.index, stock_data['roe'] * 100,
                     marker='s', linestyle='--', label=f'{real_name} ROE')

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
# 2. 主执行流程
# ==========================================
if __name__ == "__main__":
    cache_directory = "./raw_data"

    # # --- 任务 A: 独立运行的下载功能 ---
    # print("\n[执行任务 A] 更新全市场基础信息...")
    # standalone_downloader = TushareDownloader(cache_dir=cache_directory)
    # # 你可以通过修改 overwrite 参数来强制更新
    # basic_df = standalone_downloader.download_stock_basic(overwrite=False)
    # print(f"全市场股票数量: {len(basic_df)}")

    # 股票名转换为股票代码
    basic_df = pd.read_csv("./raw_data/stock_basic.csv")
    target_names = ["贵州茅台", "五粮液", "泸州老窖"]
    name_to_code = basic_df.set_index('name')['ts_code'].to_dict()
    target_codes = [name_to_code[name] for name in target_names if name in name_to_code]
    print(f"转换后的代码列表: {target_codes}")

    # --- 任务 B: 运行财务分析管线 ---
    print("\n[执行任务 B] 运行价值投资分析管线...")
    engine = DataEngine(cache_dir=cache_directory)
    registry = ComponentRegistry()

    registry.register_analyzer('ROE', calc_roe)
    registry.register_chart('Overview', plot_overview)

    # 第一次设置 force_download=True 下载，之后改为 False 感受本地秒读
    payload = engine.build_payload(ts_codes=target_codes, force_download=False)
    print(payload)

    if payload.is_empty():
        print("No data loaded. Check your token, network, or cache directory.")
    else:
        print("2. Running analysis (Calculating ROE)...")
        registry.run_analysis(payload, 'ROE')

        print("3. Generating visualization...")
        registry.draw_chart(payload, 'Overview', title="Maotai vs Wuliangye Fundamental Comparison")

        print("\n--- Pipeline Finished ---")
        print("Preview of the MultiIndex Data Cube (Bottom 5 rows):")
        print(payload.data[['total_revenue', 'roe']].tail())
