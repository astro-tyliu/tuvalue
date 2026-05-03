"""
数据访问层：提供统一的数据访问接口，支持中文列名索引
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Union, List
from config import COLUMN_MAPPINGS, REVERSE_MAPPINGS, STOCK_DATA_DIR
from general import code_name, nan2zero, data_year

# 表名映射：文件表名 -> COLUMN_MAPPINGS中的键名
TABLE_NAME_MAP = {
    "income": "income",
    "balancesheet": "balance_sheet",
    "cashflow": "cash_flow",
    "fina_indicator": "financial_indicator",
    "fina_mainbz": "main_business",
    "dividend": "dividend",
    "daily_basic": "daily_indicator",
}


class StockDataAccessor:
    """
    股票数据访问器：提供统一的数据访问接口，支持中文列名
    """
    
    def __init__(self, stock: Union[str, int]):
        """
        初始化数据访问器
        
        Parameters
        ----------
        stock : str or int
            股票代码或股票名称
        """
        self.ts_code, self.ts_name = code_name(stock)
        self.stock_dir = STOCK_DATA_DIR / self.ts_name
        
        # 缓存已加载的数据
        self._cache = {}
        
    def _load_table(self, table_name: str, use_chinese: bool = True) -> pd.DataFrame:
        """
        加载数据表
        
        Parameters
        ----------
        table_name : str
            表名（英文）
        use_chinese : bool
            是否使用中文列名
        
        Returns
        -------
        pd.DataFrame
            数据表
        """
        if table_name in self._cache:
            return self._cache[table_name]
        
        file_path = self.stock_dir / f"{table_name}.csv"
        
        if not file_path.exists():
            raise FileNotFoundError(
                f"数据文件不存在: {file_path}\n"
                f"请先使用 data_io.downloader 下载数据"
            )
        
        df = pd.read_csv(file_path)
        df = nan2zero(df)
        
        # 转换为中文列名
        # COLUMN_MAPPINGS现在是中文->英文的映射
        # REVERSE_MAPPINGS是英文->中文的映射，用于将英文列名转换为中文列名
        # 需要将文件表名映射到COLUMN_MAPPINGS中的键名
        mapping_key = TABLE_NAME_MAP.get(table_name, table_name)
        if use_chinese and mapping_key in REVERSE_MAPPINGS:
            reverse_mapping = REVERSE_MAPPINGS[mapping_key]
            # 只重命名存在的英文列名
            existing_cols = {k: v for k, v in reverse_mapping.items() if k in df.columns}
            df = df.rename(columns=existing_cols)
        
        self._cache[table_name] = df
        return df
    
    def get_income(self, use_chinese: bool = True) -> pd.DataFrame:
        """获取利润表"""
        return self._load_table("income", use_chinese)
    
    def get_balance_sheet(self, use_chinese: bool = True) -> pd.DataFrame:
        """获取资产负债表"""
        return self._load_table("balancesheet", use_chinese)
    
    def get_cash_flow(self, use_chinese: bool = True) -> pd.DataFrame:
        """获取现金流量表"""
        return self._load_table("cashflow", use_chinese)
    
    def get_financial_indicator(self, use_chinese: bool = True) -> pd.DataFrame:
        """获取财务指标数据"""
        return self._load_table("fina_indicator", use_chinese)
    
    def get_main_business(self, use_chinese: bool = True) -> pd.DataFrame:
        """获取主营业务构成"""
        return self._load_table("fina_mainbz", use_chinese)
    
    def get_dividend(self, use_chinese: bool = True) -> pd.DataFrame:
        """获取分红送股数据"""
        return self._load_table("dividend", use_chinese)
    
    def get_daily_indicator(self, use_chinese: bool = True) -> pd.DataFrame:
        """获取每日指标"""
        return self._load_table("daily_basic", use_chinese)
    
    def get_annual_data(
        self, 
        table_name: str, 
        use_chinese: bool = True
    ) -> pd.DataFrame:
        """
        获取年度数据（仅保留年报数据）
        
        Parameters
        ----------
        table_name : str
            表名
        use_chinese : bool
            是否使用中文列名
        
        Returns
        -------
        pd.DataFrame
            年度数据
        """
        df = self._load_table(table_name, use_chinese)
        
        # 获取上市日期
        from config import ROOT_PATH
        sb_path = ROOT_PATH / "stock basic.csv"
        if not sb_path.exists():
            sb_path = ROOT_PATH / "raw_data" / "stock_basic.csv"
        sb = pd.read_csv(sb_path)
        list_date = np.array(sb[sb['name'] == self.ts_name]['list_date'])[0]
        
        # 提取年度数据
        return data_year(df, list_date)
    
    def get_column(
        self, 
        table_name: str, 
        column_name: str, 
        use_chinese: bool = True
    ) -> pd.Series:
        """
        获取指定表的指定列（支持中文列名）
        
        Parameters
        ----------
        table_name : str
            表名（英文）
        column_name : str
            列名（中文或英文）
        use_chinese : bool
            是否使用中文列名
        
        Returns
        -------
        pd.Series
            列数据
        """
        df = self._load_table(table_name, use_chinese)
        
        # 将文件表名映射到COLUMN_MAPPINGS中的键名
        mapping_key = TABLE_NAME_MAP.get(table_name, table_name)
        
        # 如果使用中文列名，但传入的是英文列名，需要转换为中文
        if use_chinese:
            # 检查是否是英文列名（在REVERSE_MAPPINGS中）
            if mapping_key in REVERSE_MAPPINGS and column_name in REVERSE_MAPPINGS[mapping_key]:
                column_name = REVERSE_MAPPINGS[mapping_key][column_name]
        else:
            # 如果不使用中文列名，但传入的是中文列名，需要转换为英文
            if mapping_key in COLUMN_MAPPINGS and column_name in COLUMN_MAPPINGS[mapping_key]:
                column_name = COLUMN_MAPPINGS[mapping_key][column_name]
        
        if column_name not in df.columns:
            raise KeyError(
                f"列 '{column_name}' 不存在于表 '{table_name}'\n"
                f"可用列: {list(df.columns)}"
            )
        
        return df[column_name]
    
    def clear_cache(self):
        """清除缓存"""
        self._cache.clear()


class PeerDataAccessor:
    """
    同行数据访问器：批量访问同行业股票数据
    """
    
    def __init__(self, stock: Union[str, int]):
        """
        初始化同行数据访问器
        
        Parameters
        ----------
        stock : str or int
            股票代码或股票名称
        """
        self.ts_code, self.ts_name = code_name(stock)
        self._load_peer_list()
    
    def _load_peer_list(self):
        """加载同行列表"""
        sb = pd.read_csv(Path(__file__).parent.parent / "stock basic.csv")
        industry = np.array(sb[sb['name'] == self.ts_name]['industry'])[0]
        self.peer_table = sb[sb['industry'] == industry]
        self.peer_names = self.peer_table['name'].tolist()
        self.peer_codes = self.peer_table['ts_code'].tolist()
    
    def get_peer_data(
        self, 
        table_name: str, 
        use_chinese: bool = True
    ) -> dict[str, pd.DataFrame]:
        """
        获取所有同行的指定表数据
        
        Parameters
        ----------
        table_name : str
            表名
        use_chinese : bool
            是否使用中文列名
        
        Returns
        -------
        dict
            股票名称 -> 数据表的字典
        """
        result = {}
        for name, code in zip(self.peer_names, self.peer_codes):
            try:
                accessor = StockDataAccessor(code)
                result[name] = accessor._load_table(table_name, use_chinese)
            except FileNotFoundError:
                continue
        return result
