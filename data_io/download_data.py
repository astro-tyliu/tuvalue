"""
数据下载模块：独立的数据下载功能，只负责从tushare下载数据
"""
import os
from pathlib import Path
import tushare as ts
import pandas as pd
from config import COLUMN_MAPPINGS, REVERSE_MAPPINGS, STOCK_DATA_DIR, TUSHARE_TOKEN

__all__ = ['download_stock_basic', 'download_financial_data', 'TushareDownloader']


TABLE_MAP = {
    "income": "利润表",
    "balancesheet": "资产负债表",
    "cashflow": "现金流量表",
    "fina_indicator": "财务指标数据",
    "fina_mainbz": "主营业务构成",
    "dividend": "分红送股数据",
    "express": "业绩快报",
    "daily_basic": "每日指标",
}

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


def download_stock_basic(
    output_dir: str = None,
    filename: str = "stock_basic.csv",
    overwrite: bool = False,
):
    """
    下载A股股票基本信息
    
    Parameters
    ----------
    output_dir : str, optional
        输出目录，默认使用config中的DATA_DIR
    filename : str
        文件名
    overwrite : bool
        是否覆盖已存在的文件
    
    Returns
    -------
    Path
        保存的文件路径
    """
    if not TUSHARE_TOKEN:
        raise RuntimeError("TUSHARE_TOKEN未设置，请在环境变量中设置或修改config.py")
    
    ts.set_token(TUSHARE_TOKEN)
    pro = ts.pro_api()

    if output_dir is None:
        from config import DATA_DIR
        output_dir = DATA_DIR
    
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / filename

    if out_path.exists() and not overwrite:
        return out_path

    df = pro.stock_basic()
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    
    # 同时保存到项目根目录（兼容旧代码）
    root_path = Path(__file__).parent.parent
    root_path.mkdir(exist_ok=True)
    df.to_csv(root_path / "stock basic.csv", index=False, encoding="utf-8-sig")
    
    return out_path


def download_financial_data(
    stock: str | int,
    tables: list[str] | None = None,
    out_dir: Path | None = None,
    use_chinese_columns: bool = True,
):
    """
    下载单只股票的财务数据

    Parameters
    ----------
    stock : str or int
        股票代码或股票名称
    tables : list of str or None
        要下载的表列表，如 ['income', 'cashflow']
        如果为None，下载所有表
    out_dir : Path, optional
        输出目录，默认使用config中的STOCK_DATA_DIR
    use_chinese_columns : bool
        是否将列名转换为中文
    
    Returns
    -------
    dict
        表名 -> 文件路径的字典
    """
    from general import code_name
    
    if not TUSHARE_TOKEN:
        raise RuntimeError("TUSHARE_TOKEN未设置，请在环境变量中设置或修改config.py")
    
    ts_code, stock_name = code_name(stock)
    ts.set_token(TUSHARE_TOKEN)
    pro = ts.pro_api()

    if out_dir is None:
        out_dir = STOCK_DATA_DIR
    
    stock_dir = out_dir / stock_name
    stock_dir.mkdir(parents=True, exist_ok=True)

    if tables is None:
        tables = list(TABLE_MAP.keys())

    result = {}
    for table in tables:
        if not hasattr(pro, table):
            print(f"警告: 不支持的表 '{table}'，跳过")
            continue

        print(f"正在下载 {table} ({TABLE_MAP.get(table, table)})...")

        try:
            df = getattr(pro, table)(ts_code=ts_code)
        except Exception as e:
            print(f"  -> 下载失败: {e}")
            continue

        if df.empty:
            print(f"  -> 无数据")
            continue

        # 去重
        for key in ("end_date", "trade_date"):
            if key in df.columns:
                df = df.drop_duplicates(key)
                break

        # 转换为中文列名
        # COLUMN_MAPPINGS现在是中文->英文的映射
        # REVERSE_MAPPINGS是英文->中文的映射，用于将英文列名转换为中文列名
        # 需要将文件表名映射到COLUMN_MAPPINGS中的键名
        mapping_key = TABLE_NAME_MAP.get(table, table)
        if use_chinese_columns and mapping_key in REVERSE_MAPPINGS:
            reverse_mapping = REVERSE_MAPPINGS[mapping_key]
            # 只重命名存在的英文列名
            existing_cols = {k: v for k, v in reverse_mapping.items() if k in df.columns}
            df = df.rename(columns=existing_cols)

        file_path = stock_dir / f"{table}.csv"
        df.to_csv(file_path, index=False, encoding="utf-8-sig")
        result[table] = file_path

        print(f"  -> 已保存到 {file_path}")

    return result


class TushareDownloader:
    """
    Tushare数据下载器：封装数据下载功能
    """
    
    def __init__(self):
        """初始化下载器"""
        if not TUSHARE_TOKEN:
            raise RuntimeError("TUSHARE_TOKEN未设置")
        ts.set_token(TUSHARE_TOKEN)
        self.pro = ts.pro_api()
    
    def download_stock(self, stock: str | int, tables: list[str] | None = None):
        """
        下载单只股票的所有财务数据
        
        Parameters
        ----------
        stock : str or int
            股票代码或股票名称
        tables : list of str or None
            要下载的表列表
        
        Returns
        -------
        dict
            表名 -> 文件路径的字典
        """
        return download_financial_data(stock, tables)
    
    def download_peer_stocks(self, stock: str | int, tables: list[str] | None = None):
        """
        下载同行业所有股票的数据
        
        Parameters
        ----------
        stock : str or int
            股票代码或股票名称
        tables : list of str or None
            要下载的表列表
        
        Returns
        -------
        dict
            股票名称 -> {表名 -> 文件路径} 的字典
        """
        from general import code_name
        import pandas as pd
        import numpy as np
        
        ts_code, ts_name = code_name(stock)
        sb_path = Path(__file__).parent.parent / "stock basic.csv"
        if not sb_path.exists():
            sb_path = Path(__file__).parent.parent / "raw_data" / "stock_basic.csv"
        sb = pd.read_csv(sb_path)
        industry = np.array(sb[sb['name'] == ts_name]['industry'])[0]
        peer_table = sb[sb['industry'] == industry]
        
        result = {}
        for _, row in peer_table.iterrows():
            peer_code = row['ts_code']
            peer_name = row['name']
            print(f"\n下载 {peer_name} ({peer_code}) 的数据...")
            try:
                result[peer_name] = self.download_stock(peer_code, tables)
            except Exception as e:
                print(f"下载 {peer_name} 失败: {e}")
                continue
        
        return result
