"""
单个股票财务分析模块：方便按报告期取表、取列，便于后续画图与同比分析
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, List, Dict
from data_io.data_accessor import StockDataAccessor
from general import data_year, nan2zero, filter_by_report_period, REPORT_PERIOD_SUFFIX
from config import ROOT_PATH


# 报告期类型：用于 get_* 的 period 参数
PERIOD_ANNUAL = '年报'
PERIOD_Q3 = '三季报'
PERIOD_HALF = '中报'
PERIOD_Q1 = '一季报'


class SingleStockAnalysis:
    """
    单个股票财务分析类：以便捷取数为主，方便后续画图、历年同比分析。

    使用方式示例：
        ana = SingleStockAnalysis('贵州茅台')
        # 直接拿利润表（默认年报）
        df = ana.get_income()
        # 指定报告期：三季报
        df_q3 = ana.get_income(period='三季报')
        # 拿资产负债表
        bs = ana.get_balance_sheet(period='年报')
        # 拿某一列（用于画图、同比）
        rev = ana.get_column('income', '营业总收入', period='年报')
    """

    def __init__(self, stock: str | int):
        """
        初始化分析器（仅加载基本信息，不预加载全部年度表数据）。

        Parameters
        ----------
        stock : str or int
            股票代码或股票名称
        """
        self.accessor = StockDataAccessor(stock)
        self.ts_code = self.accessor.ts_code
        self.ts_name = self.accessor.ts_name
        self._load_basic_info()

    def _load_basic_info(self):
        """加载股票基本信息（上市日期、行业）。"""
        sb_path = ROOT_PATH / 'stock basic.csv'
        if not sb_path.exists():
            sb_path = ROOT_PATH / 'raw_data' / 'stock_basic.csv'
        sb = pd.read_csv(sb_path)
        row = sb[sb['name'] == self.ts_name]
        if row.empty:
            raise ValueError(f"未找到股票: {self.ts_name}")
        self.list_date = int(np.array(row['list_date'])[0])
        self.industry = np.array(row['industry'])[0]

    def _get_table_raw(self, table_key: str) -> pd.DataFrame:
        """从 accessor 取原始表（中文列名），并 nan2zero。"""
        method_map = {
            'income': self.accessor.get_income,
            'balance_sheet': self.accessor.get_balance_sheet,
            'cash_flow': self.accessor.get_cash_flow,
            'financial_indicator': self.accessor.get_financial_indicator,
        }
        if table_key not in method_map:
            raise ValueError(f"不支持的表: {table_key}，可选: {list(method_map.keys())}")
        df = method_map[table_key]()
        return nan2zero(df.copy())

    def get_income(self, period: Optional[str] = '年报') -> pd.DataFrame:
        """
        获取利润表，可指定报告期类型。

        Parameters
        ----------
        period : str or None
            '年报'、'三季报'、'中报'/'半年报'、'一季报'；None 表示全部报告期（仅过滤上市后、按报告期去重）

        Returns
        -------
        pd.DataFrame
            利润表，含「报告期」列，按报告期升序
        """
        df = self._get_table_raw('income')
        return filter_by_report_period(df, period, self.list_date)

    def get_balance_sheet(self, period: Optional[str] = '年报') -> pd.DataFrame:
        """
        获取资产负债表，可指定报告期类型。

        Parameters
        ----------
        period : str or None
            同 get_income

        Returns
        -------
        pd.DataFrame
            资产负债表，含「报告期」列
        """
        df = self._get_table_raw('balance_sheet')
        return filter_by_report_period(df, period, self.list_date)

    def get_cash_flow(self, period: Optional[str] = '年报') -> pd.DataFrame:
        """
        获取现金流量表，可指定报告期类型。

        Parameters
        ----------
        period : str or None
            同 get_income

        Returns
        -------
        pd.DataFrame
            现金流量表，含「报告期」列
        """
        df = self._get_table_raw('cash_flow')
        return filter_by_report_period(df, period, self.list_date)

    def get_financial_indicator(self, period: Optional[str] = '年报') -> pd.DataFrame:
        """
        获取财务指标表，可指定报告期类型。

        Parameters
        ----------
        period : str or None
            同 get_income

        Returns
        -------
        pd.DataFrame
            财务指标表，含「报告期」列
        """
        df = self._get_table_raw('financial_indicator')
        return filter_by_report_period(df, period, self.list_date)

    def get_column(
        self,
        table_name: str,
        column_name: str,
        period: Optional[str] = '年报',
    ) -> pd.Series:
        """
        获取指定表的指定列（中文列名），便于画图或做同比。

        Parameters
        ----------
        table_name : str
            'income'（利润表）、'balance_sheet'（资产负债表）、'cash_flow'（现金流量表）、'financial_indicator'（财务指标）
        column_name : str
            中文列名
        period : str or None
            报告期类型，同 get_income

        Returns
        -------
        pd.Series
            列数据，索引为 0,1,2,...；可通过对应表的「报告期」列对齐历年
        """
        df = self._get_table_by_name(table_name, period)
        if column_name not in df.columns:
            raise KeyError(
                f"列 '{column_name}' 不存在\n可用列: {list(df.columns)}"
            )
        idx_col = '报告期' if '报告期' in df.columns else 'end_date'
        return df.set_index(idx_col)[column_name]

    def _get_table_by_name(self, table_name: str, period: Optional[str]) -> pd.DataFrame:
        """根据表名和报告期返回表。"""
        getters = {
            'income': self.get_income,
            'balance_sheet': self.get_balance_sheet,
            'cash_flow': self.get_cash_flow,
            'financial_indicator': self.get_financial_indicator,
        }
        if table_name not in getters:
            raise ValueError(f"不支持的表名: {table_name}，可选: {list(getters.keys())}")
        return getters[table_name](period=period)

    def report_periods(self, period: Optional[str] = '年报') -> pd.Series:
        """
        获取当前 period 下的报告期序列（如 20201231, 20211231, ...），便于与 get_column 对齐或做横轴。

        Parameters
        ----------
        period : str or None
            同 get_income

        Returns
        -------
        pd.Series
            报告期
        """
        df = self.get_income(period=period)  # 用任意一张表取报告期即可
        return df['报告期'] if '报告期' in df.columns else df['end_date']

    def f_ann_date(self, period: Optional[str] = '年报') -> pd.Series:
        """给定报告期对应的年份序列（如 2020, 2021, ...），兼容旧代码中 analysis.years 的用法。"""
        rp = self.report_periods(period=period)
        return (rp.astype(int) // 10000).astype(int)

    def calculate_growth_rate(
        self,
        table_name: str,
        column_name: str,
        period: Optional[str] = '年报',
    ) -> pd.Series:
        """
        计算指定列同比/环比增长率（本期相对上一期的增长率）。

        Parameters
        ----------
        table_name : str
            表名
        column_name : str
            列名（中文）
        period : str or None
            报告期类型

        Returns
        -------
        pd.Series
            增长率序列（上一期为基础），索引为报告期，首期为 NaN
        """
        data = self.get_column(table_name, column_name, period=period)
        return data.pct_change()

    def calculate_ratio(
        self,
        numerator_table: str,
        numerator_col: str,
        denominator_table: str,
        denominator_col: str,
        period: Optional[str] = '年报',
    ) -> pd.Series:
        """
        计算两列之比（分子/分母），按报告期对齐。

        Parameters
        ----------
        numerator_table, numerator_col : str
            分子表名与列名
        denominator_table, denominator_col : str
            分母表名与列名
        period : str or None
            报告期类型

        Returns
        -------
        pd.Series
            比率序列
        """
        num = self.get_column(numerator_table, numerator_col, period=period)
        den = self.get_column(denominator_table, denominator_col, period=period)
        return num / den.replace(0, np.nan)

    # ---------- 以下为便捷指标方法（默认年报，便于后续画图） ----------

    def get_profitability_indicators(self, period: Optional[str] = '年报') -> pd.DataFrame:
        """获取盈利能力指标（ROE、ROA、销售净利率、销售毛利率）。"""
        fi = self.get_financial_indicator(period=period)
        cols = [
            '净资产收益率(扣除非经常损益)',
            '总资产报酬率',
            '销售净利率',
            '销售毛利率',
        ]
        return fi[['报告期'] + [c for c in cols if c in fi.columns]].copy()

    def get_solvency_indicators(self, period: Optional[str] = '年报') -> pd.DataFrame:
        """获取偿债能力指标（资产负债率、流动比率、速动比率）。"""
        fi = self.get_financial_indicator(period=period)
        bs = self.get_balance_sheet(period=period)
        idx_col = '报告期' if '报告期' in bs.columns else 'end_date'
        out = bs[[idx_col]].copy()
        if '流动比率' in fi.columns:
            out['流动比率'] = fi['流动比率'].values
        if '速动比率' in fi.columns:
            out['速动比率'] = fi['速动比率'].values
        if '负债合计' in bs.columns and '资产总计' in bs.columns:
            out['资产负债率'] = (bs['负债合计'] / bs['资产总计'].replace(0, np.nan)).values
        return out

    def get_operating_indicators(self, period: Optional[str] = '年报') -> pd.DataFrame:
        """获取营运能力指标（总资产周转率、应收账款周转率、存货周转率）。"""
        fi = self.get_financial_indicator(period=period)
        cols = ['总资产周转率', '应收账款周转率', '存货周转率']
        return fi[['报告期'] + [c for c in cols if c in fi.columns]].copy()

    def get_cash_flow_indicators(self, period: Optional[str] = '年报') -> pd.DataFrame:
        """获取现金流相关指标。"""
        cf = self.get_cash_flow(period=period)
        income = self.get_income(period=period)
        out = cf[['报告期']].copy()
        if '经营活动产生的现金流量净额' in cf.columns:
            out['经营活动产生的现金流量净额'] = cf['经营活动产生的现金流量净额']
            if '购建固定资产、无形资产和其他长期资产支付的现金' in cf.columns:
                out['自由现金流'] = (
                    cf['经营活动产生的现金流量净额']
                    - cf['购建固定资产、无形资产和其他长期资产支付的现金']
                )
            if '净利润(含少数股东损益)' in income.columns:
                out['经营现金流/净利润'] = (
                    cf['经营活动产生的现金流量净额']
                    / income['净利润(含少数股东损益)'].replace(0, np.nan)
                )
        return out
