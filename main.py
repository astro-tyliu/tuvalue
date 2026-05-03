"""
股票财务分析主程序
"""
import time
from pathlib import Path
from data_io import download_stock_basic, TushareDownloader
from analysis import SingleStockAnalysis, PeerComparison
from visualization import FinancialPlotter
import matplotlib as mpl
mpl.use("TkAgg")


def download_data_example():
    """数据下载示例"""
    print("=" * 50)
    print("数据下载示例")
    print("=" * 50)
    
    # 下载股票基本信息
    download_stock_basic()
    
    # 下载单只股票的财务数据
    downloader = TushareDownloader()
    downloader.download_stock('000858.SZ')  # 五粮液


def single_stock_analysis_example():
    """单个股票分析示例"""
    print("=" * 50)
    print("单个股票分析示例")
    print("=" * 50)
    
    # 创建分析器
    analysis = SingleStockAnalysis('000858.SZ')  # 五粮液

    period = '三季报'
    income = analysis.get_income(period=period)
    print(income.columns)
    print(analysis.f_ann_date(period))

    plotter = FinancialPlotter(analysis.ts_name)

    font = {
        'title_fontsize': 16,
        'tick_fontsize': 14,
    }

    unit = '亿元'

    # 绘制营业收入趋势（传入 years 使 x 轴显示年份，顺序为早→近）
    plotter.plot_time_series(
        data_dict={'营业收入': income['营业收入'],
                   '营业成本': income['减:营业成本'],
                   '净利润': income['净利润(含少数股东损益)'],
                   '归母净利润': income['净利润(不含少数股东损益)']},
        title=f'{period}',
        ylabel=f'{unit}',
        filename='营业收入趋势',
        show=True,
        years=analysis.f_ann_date(period),
        font=font,
        unit=unit
    )


def peer_comparison_example():
    """同行对比分析示例"""
    print("=" * 50)
    print("同行对比分析示例")
    print("=" * 50)
    
    # 创建同行对比分析器
    comparison = PeerComparison('000858.SZ')  # 五粮液
    
    # 对比ROE
    roe_comparison = comparison.compare_indicator(
        'financial_indicator',
        '净资产收益率(扣除非经常损益)',
        report_period=20201231
    )
    print("\nROE对比:")
    print(roe_comparison)
    
    # 绘制对比图
    font = {
        'title_fontsize': 16,
        'tick_fontsize': 14,
    }
    plotter = FinancialPlotter(comparison.ts_name)
    plotter.plot_barh_comparison(
        data=roe_comparison.set_index('股票名称')['指标值'],
        title='ROE同行对比',
        xlabel='净资产收益率（%）',
        filename='ROE同行对比',
        highlight=comparison.ts_name,
        show=False
    )
    
    # 对比多个指标
    indicators = [
        {'table_name': 'financial_indicator', 'column_name': '净资产收益率(扣除非经常损益)'},
        {'table_name': 'financial_indicator', 'column_name': '销售净利率'},
        {'table_name': 'financial_indicator', 'column_name': '总资产周转率'},
    ]
    multi_comparison = comparison.compare_multiple_indicators(indicators, report_period=20201231)
    print("\n多指标对比:")
    print(multi_comparison)


if __name__ == '__main__':
    start = time.time()
    
    # 配置matplotlib中文字体
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    
    # 示例1: 数据下载
    download_data_example()
    
    # 示例2: 单个股票分析
    single_stock_analysis_example()
    
    # 示例3: 同行对比分析
    # peer_comparison_example()
    
    end = time.time()
    print(f'\n耗时: {end - start:.2f} 秒')
