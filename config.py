"""
配置模块：统一管理列名映射和项目配置
"""
from pathlib import Path
import os

# 项目根路径
ROOT_PATH = Path(__file__).parent

# 兼容旧代码的root_path
root_path = str(ROOT_PATH) + '/'

# Tushare Token（从环境变量读取）
TUSHARE_TOKEN = os.getenv("TUSHARE_TOKEN", "")

# 数据存储路径
DATA_DIR = ROOT_PATH / "raw_data"
STOCK_DATA_DIR = ROOT_PATH / "various_stocks"

# 列名映射字典（从params.py导入）
from params import (
    income_columns,
    balance_sheet_columns,
    cash_flow_columns,
    financial_indicator_columns,
    daily_indicator_columns,
    main_business_columns,
    dividend_columns,
)

# 所有列名映射的字典（中文键 -> 英文值）
# 注意：params.py中的字典已经是中文键->英文值的格式
COLUMN_MAPPINGS = {
    "income": income_columns,
    "balance_sheet": balance_sheet_columns,
    "cash_flow": cash_flow_columns,
    "financial_indicator": financial_indicator_columns,
    "daily_indicator": daily_indicator_columns,
    "main_business": main_business_columns,
    "dividend": dividend_columns,
}

# 反向映射：英文列名 -> 中文列名（用于将英文列名转换为中文列名）
def create_reverse_mapping(mapping_dict):
    """创建反向映射字典（英文 -> 中文）"""
    return {v: k for k, v in mapping_dict.items()}

# 为每个表创建反向映射（英文 -> 中文）
REVERSE_MAPPINGS = {
    table: create_reverse_mapping(mapping)
    for table, mapping in COLUMN_MAPPINGS.items()
}


def convert_to_chinese_columns(df: 'pd.DataFrame', table_name: str) -> 'pd.DataFrame':
    """
    将DataFrame的英文列名转换为中文列名
    
    Parameters
    ----------
    df : pd.DataFrame
        原始DataFrame（英文列名）
    table_name : str
        表名（如 'income', 'balance_sheet' 等）
    
    Returns
    -------
    pd.DataFrame
        列名已转换为中文的DataFrame
    """
    import pandas as pd
    
    if table_name not in REVERSE_MAPPINGS:
        return df
    
    reverse_mapping = REVERSE_MAPPINGS[table_name]
    # 只重命名存在的英文列名
    existing_cols = {k: v for k, v in reverse_mapping.items() if k in df.columns}
    return df.rename(columns=existing_cols)


def enable_chinese_indexing(df: 'pd.DataFrame', table_name: str) -> 'pd.DataFrame':
    """
    为DataFrame启用中文索引支持
    如果DataFrame的列名是英文，会自动转换为中文
    
    Parameters
    ----------
    df : pd.DataFrame
        原始DataFrame
    table_name : str
        表名（如 'income', 'balance_sheet' 等）
    
    Returns
    -------
    pd.DataFrame
        支持中文索引的DataFrame
    """
    # 检查列名是否已经是中文（通过检查是否在COLUMN_MAPPINGS的键中）
    if table_name in COLUMN_MAPPINGS:
        chinese_cols = set(COLUMN_MAPPINGS[table_name].keys())
        # 如果DataFrame的列名中有中文列名，说明已经是中文列名了
        if any(col in chinese_cols for col in df.columns):
            return df
    
    # 否则转换为中文列名
    return convert_to_chinese_columns(df, table_name)
