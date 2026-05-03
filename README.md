# 股票财务分析系统

一个高度模块化的股票财务分析系统，基于tushare数据源进行财务分析。

## 项目结构

```
stock/
├── config.py                 # 配置模块：列名映射和项目配置
├── params.py                 # 参数定义（列名映射字典）
├── general.py                # 通用工具函数
├── main.py                   # 主程序入口
│
├── data_io/                  # 数据IO模块
│   ├── download_data.py      # 数据下载功能
│   └── data_accessor.py      # 数据访问层（支持中文索引）
│
├── analysis/                 # 分析模块
│   ├── single_stock_analysis.py  # 单个股票分析
│   └── peer_comparison.py        # 同行对比分析
│
└── visualization/            # 可视化模块
    └── plotter.py            # 统一绘图接口
```

## 核心特性

1. **独立的数据层**：数据下载功能完全独立，后续分析只基于已下载的数据
2. **中文索引支持**：通过中文列名访问数据，无需记忆英文表头
3. **高度模块化**：各模块职责清晰，易于扩展
4. **丰富的分析功能**：
   - 单个股票财务数据历年变化分析
   - 同行对比分析
   - 盈利能力、偿债能力、营运能力、现金流等指标分析

## 快速开始

### 1. 环境配置

设置tushare token：
```bash
export TUSHARE_TOKEN="your_token_here"
```

或在 `config.py` 中直接设置。

### 2. 下载数据

```python
from data_io import download_stock_basic, TushareDownloader

# 下载股票基本信息
download_stock_basic()

# 下载单只股票的财务数据
downloader = TushareDownloader()
downloader.download_stock('000002.SZ')  # 万科A
```

### 3. 单个股票分析

```python
from analysis import SingleStockAnalysis
from visualization import FinancialPlotter

# 创建分析器
analysis = SingleStockAnalysis('000002.SZ')

# 使用中文列名获取数据
revenue = analysis.get_column('income', '营业总收入')
print(revenue)

# 获取盈利能力指标
profitability = analysis.get_profitability_indicators()
print(profitability)

# 绘制图表
plotter = FinancialPlotter(analysis.ts_name)
plotter.plot_time_series(
    data_dict={'营业总收入': revenue},
    title='营业收入趋势',
    ylabel='营业收入（元）',
    filename='营业收入趋势'
)
```

### 4. 同行对比分析

```python
from analysis import PeerComparison
from visualization import FinancialPlotter

# 创建同行对比分析器
comparison = PeerComparison('000002.SZ')

# 对比ROE
roe_comparison = comparison.compare_indicator(
    'financial_indicator',
    '净资产收益率(扣除非经常损益)',
    report_period=20201231
)

# 绘制对比图
plotter = FinancialPlotter(comparison.ts_name)
plotter.plot_barh_comparison(
    data=roe_comparison.set_index('股票名称')['指标值'],
    title='ROE同行对比',
    xlabel='净资产收益率（%）',
    filename='ROE同行对比',
    highlight=comparison.ts_name
)
```

## 数据访问

### 使用中文列名

所有数据访问都支持中文列名：

```python
from data_io import StockDataAccessor

accessor = StockDataAccessor('000002.SZ')

# 获取利润表
income = accessor.get_income()  # 列名已转换为中文

# 获取指定列
revenue = accessor.get_column('income', '营业总收入')

# 获取年度数据
income_year = accessor.get_annual_data('income')
```

## 扩展开发

### 添加新的分析指标

在 `analysis/single_stock_analysis.py` 中添加新方法：

```python
def get_custom_indicator(self) -> pd.DataFrame:
    """自定义指标"""
    indicators = pd.DataFrame(index=self.f_ann_date)
    # 计算逻辑
    return indicators
```

### 添加新的图表类型

在 `visualization/plotter.py` 中添加新方法：

```python
def plot_custom_chart(self, data, title, filename):
    """自定义图表"""
    # 绘图逻辑
    pass
```

## 注意事项

1. 首次使用需要下载股票基本信息和财务数据
2. 数据下载需要tushare token，请确保已设置
3. 图表保存路径：`various_stocks/{股票名称}/figures/`
4. 所有数据访问都基于已下载的数据，不会实时从tushare获取

## 依赖

- pandas
- numpy
- matplotlib
- tushare

## 许可证

MIT License
