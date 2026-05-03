"""
通用工具函数模块
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional
from config import ROOT_PATH, REVERSE_MAPPINGS

# 报告期类型与报告期日期后缀的对应（报告期格式 YYYYMMDD，后缀即 MMDD）
REPORT_PERIOD_SUFFIX = {
    '年报': '1231',
    '三季报': '0930',
    '中报': '0630',
    '半年报': '0630',
    '一季报': '0331',
}

__all__ = ['code_name', 'nan2zero', 'data_year', 'filter_by_report_period', 'read_csv_with_chinese', 'REPORT_PERIOD_SUFFIX']


def code_name(stock):
    """
    将股票代码或名称转换为ts_code和股票名称
    
    Parameters
    ----------
    stock : str or int
        股票代码（6位数字或9位ts_code）或股票名称
    
    Returns
    -------
    tuple
        (ts_code, ts_name)
    """
    ts_code = None
    sb_path = ROOT_PATH / 'stock basic.csv'
    if not sb_path.exists():
        sb_path = ROOT_PATH / 'raw_data' / 'stock_basic.csv'
    sb = pd.read_csv(sb_path)
    if isinstance(stock, int):
        stock = str(stock)
    try:
        int(stock[0])
    except ValueError:
        ts_name = stock
        this_line = sb[sb.name == ts_name]
        ts_code = this_line.ts_code.iloc[0]
    else:
        if len(stock) == 6:
            if stock[0] == '6':
                ts_code = stock + '.SH'
            elif stock[0] in ['0', '3']:
                ts_code = stock + '.SZ'
            elif stock[0] == '8':
                ts_code = stock + '.BJ'
        elif len(stock) == 9:
            ts_code = stock
        this_line = sb[sb.ts_code == ts_code]
        ts_name = this_line.name.iloc[0]
    return ts_code, ts_name


def nan2zero(table):
    for j in table.columns:
        for i in table.index:
            if pd.isna(table[j][i]) or table[j][i] is None:
                table.loc[i, j] = 0.0
    return table


def read_csv_with_chinese(file_path, table_name=None, **kwargs):
    """
    读取CSV文件并自动转换为中文列名（如果原始列名是英文）
    
    Parameters
    ----------
    file_path : str or Path
        CSV文件路径
    table_name : str, optional
        表名（如 'income', 'balance_sheet' 等），用于确定列名映射
        如果不提供，会尝试从文件名推断
    **kwargs
        传递给pd.read_csv的其他参数
    
    Returns
    -------
    pd.DataFrame
        列名已转换为中文的DataFrame（如果原始是英文列名）
    """
    df = pd.read_csv(file_path, **kwargs)
    
    # 如果没有指定表名，尝试从文件名推断
    if table_name is None:
        file_path_str = str(file_path)
        # 常见的表名映射
        table_name_map = {
            'income': 'income',
            'balancesheet': 'balance_sheet',
            'balance_sheet': 'balance_sheet',
            'cashflow': 'cash_flow',
            'cash_flow': 'cash_flow',
            'fina_indicator': 'financial_indicator',
            'financial_indicator': 'financial_indicator',
            'fina_mainbz': 'main_business',
            'main_business': 'main_business',
            'dividend': 'dividend',
            'daily_basic': 'daily_indicator',
            'daily_indicator': 'daily_indicator',
        }
        
        for key, mapped_name in table_name_map.items():
            if key in file_path_str.lower():
                table_name = mapped_name
                break
    
    # 如果找到了表名映射，转换列名
    if table_name and table_name in REVERSE_MAPPINGS:
        reverse_mapping = REVERSE_MAPPINGS[table_name]
        # 只重命名存在的英文列名
        existing_cols = {k: v for k, v in reverse_mapping.items() if k in df.columns}
        if existing_cols:
            df = df.rename(columns=existing_cols)
    
    return df


def data_year(data_raw, list_date):
    """
    提取年度数据（仅保留年报数据）
    支持中文和英文列名
    
    Parameters
    ----------
    data_raw : pd.DataFrame
        原始数据（可以是中文或英文列名）
    list_date : int
        上市日期
    
    Returns
    -------
    pd.DataFrame
        年度数据
    """
    data_raw = data_raw.copy()
    
    # 检查是否有end_date列（英文）或报告期列（中文）
    if 'end_date' not in data_raw.columns:
        if '报告期' in data_raw.columns:
            data_raw['end_date'] = data_raw['报告期']
        else:
            raise ValueError("数据中没有找到 'end_date' 或 '报告期' 列")
    
    # 检查是否有ann_date列（英文）或公告日期列（中文）
    if 'ann_date' not in data_raw.columns:
        if '公告日期' in data_raw.columns:
            data_raw['ann_date'] = data_raw['公告日期']
        else:
            # 如果没有公告日期，使用end_date作为ann_date
            data_raw['ann_date'] = data_raw['end_date']
    
    mask = (
        data_raw['end_date'].astype(str).str[4:] == '1231'
    ) & (
        data_raw['ann_date'].astype(int) > list_date
    ) & (
        data_raw['end_date'].astype(int) // 1e4 >= list_date // 1e4
    )
    
    dt_year = data_raw.loc[mask].copy()
    dt_year = dt_year.drop_duplicates('end_date')
    return dt_year


def filter_by_report_period(data_raw: pd.DataFrame, period: Optional[str], list_date: int) -> pd.DataFrame:
    """
    按报告期类型过滤数据，并过滤上市后的数据。
    支持中文列名（报告期、公告日期）或英文列名（end_date、ann_date）。

    Parameters
    ----------
    data_raw : pd.DataFrame
        原始数据（利润表、资产负债表、现金流量表、财务指标等）
    period : str or None
        报告期类型：'年报'、'三季报'、'中报'/'半年报'、'一季报'；
        None 表示不过滤报告期类型，保留全部（仍会按上市日期过滤并按报告期去重）
    list_date : int
        上市日期（如 20200101）

    Returns
    -------
    pd.DataFrame
        过滤后的数据，按报告期升序
    """
    data_raw = data_raw.copy()
    if 'end_date' not in data_raw.columns and '报告期' in data_raw.columns:
        data_raw['end_date'] = data_raw['报告期']
    if 'ann_date' not in data_raw.columns and '公告日期' in data_raw.columns:
        data_raw['ann_date'] = data_raw['公告日期']
    if 'end_date' not in data_raw.columns:
        raise ValueError("数据中没有找到 'end_date' 或 '报告期' 列")

    end_dates = data_raw['end_date'].astype(int).astype(str).str.zfill(8)
    ann_dates = data_raw['ann_date'].astype(int) if 'ann_date' in data_raw.columns else data_raw['end_date'].astype(int)
    list_int = int(list_date)
    year_ok = (data_raw['end_date'].astype(int) // 10000 >= list_int // 10000)
    ann_ok = (ann_dates > list_int) if 'ann_date' in data_raw.columns else year_ok

    if period is not None:
        suffix = REPORT_PERIOD_SUFFIX.get(period)
        if suffix is None:
            raise ValueError(
                f"不支持的 report period: {period}，可选: {list(REPORT_PERIOD_SUFFIX.keys())}"
            )
        period_ok = (end_dates.str[4:] == suffix)
        mask = period_ok & ann_ok & year_ok
    else:
        mask = ann_ok & year_ok

    out = data_raw.loc[mask].copy()
    out = out.drop_duplicates('end_date').sort_values('end_date').reset_index(drop=True)
    return out
