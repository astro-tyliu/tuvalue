"""
使用示例：展示如何使用重构后的财务分析系统
"""
import matplotlib.pyplot as plt
from data_io import download_stock_basic, TushareDownloader, StockDataAccessor
from analysis import SingleStockAnalysis, PeerComparison
from visualization import FinancialPlotter

# 配置matplotlib中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def example_1_download_data():
    """示例1: 下载数据"""
    print("\n" + "="*60)
    print("示例1: 下载股票财务数据")
    print("="*60)
    
    # 下载股票基本信息（首次使用需要）
    print("\n1. 下载股票基本信息...")
    download_stock_basic()
    
    # 下载单只股票的财务数据
    print("\n2. 下载单只股票的财务数据...")
    downloader = TushareDownloader()
    downloader.download_stock('000002.SZ')  # 万科A
    
    print("\n数据下载完成！")


def example_2_access_data():
    """示例2: 使用中文列名访问数据"""
    print("\n" + "="*60)
    print("示例2: 使用中文列名访问数据")
    print("="*60)
    
    # 创建数据访问器
    accessor = StockDataAccessor('000002.SZ')
    
    # 获取利润表（列名已转换为中文）
    income = accessor.get_income()
    print("\n利润表列名（中文）:")
    print(list(income.columns[:10]))  # 显示前10列
    
    # 使用中文列名获取数据
    revenue = accessor.get_column('income', '营业总收入')
    print(f"\n营业总收入（最新）: {revenue.iloc[0]:,.0f} 元")
    
    # 获取年度数据
    income_year = accessor.get_annual_data('income')
    print(f"\n年度利润表数据行数: {len(income_year)}")


def example_3_single_stock_analysis():
    """示例3: 单个股票分析"""
    print("\n" + "="*60)
    print("示例3: 单个股票财务分析")
    print("="*60)
    
    # 创建分析器
    analysis = SingleStockAnalysis('000002.SZ')
    
    print(f"\n分析股票: {analysis.ts_name} ({analysis.ts_code})")
    print(f"上市日期: {analysis.list_date}")
    print(f"行业: {analysis.industry}")
    print(f"数据年份数: {len(analysis.f_ann_date)}")
    
    # 获取盈利能力指标
    profitability = analysis.get_profitability_indicators()
    print("\n盈利能力指标:")
    print(profitability.head())
    
    # 获取偿债能力指标
    solvency = analysis.get_solvency_indicators()
    print("\n偿债能力指标:")
    print(solvency.head())
    
    # 使用中文列名获取数据
    revenue = analysis.get_column('income', '营业总收入')
    net_profit = analysis.get_column('income', '净利润(含少数股东损益)')
    
    print(f"\n最新年度数据:")
    print(f"  营业总收入: {revenue.iloc[0]:,.0f} 元")
    print(f"  净利润: {net_profit.iloc[0]:,.0f} 元")
    
    # 计算增长率
    revenue_growth = analysis.calculate_growth_rate('income', '营业总收入')
    print(f"\n营业收入增长率:")
    print(revenue_growth.head())


def example_4_visualization():
    """示例4: 数据可视化"""
    print("\n" + "="*60)
    print("示例4: 数据可视化")
    print("="*60)
    
    # 创建分析器和绘图器
    analysis = SingleStockAnalysis('000002.SZ')
    plotter = FinancialPlotter(analysis.ts_name)
    
    # 获取数据
    revenue = analysis.get_column('income', '营业总收入')
    net_profit = analysis.get_column('income', '净利润(含少数股东损益)')
    profitability = analysis.get_profitability_indicators()
    
    # 绘制营业收入趋势（years 使 x 轴为年份，顺序早→近）
    print("\n1. 绘制营业收入趋势图...")
    plotter.plot_time_series(
        data_dict={'营业总收入': revenue},
        title='营业收入趋势',
        ylabel='营业收入（元）',
        filename='营业收入趋势',
        show=False,
        years=analysis.f_ann_date,
    )
    
    # 绘制盈利能力指标（索引已是年份）
    print("2. 绘制盈利能力指标图...")
    plotter.plot_time_series(
        data_dict={
            '净资产收益率': profitability['净资产收益率'],
            '总资产报酬率': profitability['总资产报酬率']
        },
        title='盈利能力指标',
        ylabel='比率（%）',
        filename='盈利能力指标',
        show=False
    )
    
    # 绘制营业收入和净利润对比
    print("3. 绘制营业收入和净利润对比图...")
    plotter.plot_time_series(
        data_dict={
            '营业总收入': revenue / 1e8,
            '净利润': net_profit / 1e8
        },
        title='营业收入与净利润',
        ylabel='金额（亿元）',
        filename='营业收入与净利润',
        show=False,
        years=analysis.f_ann_date,
    )
    
    print("\n图表已保存到:", plotter.output_dir)


def example_5_peer_comparison():
    """示例5: 同行对比分析"""
    print("\n" + "="*60)
    print("示例5: 同行对比分析")
    print("="*60)
    
    # 创建同行对比分析器
    comparison = PeerComparison('000002.SZ')
    
    print(f"\n目标股票: {comparison.ts_name}")
    print(f"行业: {comparison.industry}")
    print(f"同行数量: {len(comparison.peer_accessor.peer_names)}")
    
    # 对比ROE
    print("\n1. 对比ROE...")
    roe_comparison = comparison.compare_indicator(
        'financial_indicator',
        '净资产收益率(扣除非经常损益)',
        report_period=20201231
    )
    print(roe_comparison.head(10))
    
    # 绘制对比图
    print("\n2. 绘制ROE对比图...")
    plotter = FinancialPlotter(comparison.ts_name)
    plotter.plot_barh_comparison(
        data=roe_comparison.set_index('股票名称')['指标值'],
        title='ROE同行对比（2020年度）',
        xlabel='净资产收益率（%）',
        filename='ROE同行对比',
        highlight=comparison.ts_name,
        show=False
    )
    
    # 对比多个指标
    print("\n3. 对比多个指标...")
    indicators = [
        {'table_name': 'financial_indicator', 'column_name': '净资产收益率(扣除非经常损益)'},
        {'table_name': 'financial_indicator', 'column_name': '销售净利率'},
        {'table_name': 'financial_indicator', 'column_name': '总资产周转率'},
    ]
    multi_comparison = comparison.compare_multiple_indicators(indicators, report_period=20201231)
    print(multi_comparison.head(10))


if __name__ == '__main__':
    print("\n" + "="*60)
    print("股票财务分析系统 - 使用示例")
    print("="*60)
    
    # 运行示例（根据需要取消注释）
    
    # 示例1: 下载数据（首次使用需要）
    # example_1_download_data()
    
    # 示例2: 访问数据
    # example_2_access_data()
    
    # 示例3: 单个股票分析
    # example_3_single_stock_analysis()
    
    # 示例4: 数据可视化
    # example_4_visualization()
    
    # 示例5: 同行对比分析
    # example_5_peer_comparison()
    
    print("\n提示: 取消注释上面的示例函数来运行相应的示例")
