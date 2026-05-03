from pathlib import Path
import pandas as pd
from typing import List
from .payload import FinancialPayload
from .downloader import TushareDownloader


class DataEngine:
    """
    数据处理引擎：负责从本地缓存或通过 Downloader 读取原始数据，
    在内存中清洗并组装成带有 MultiIndex 的 FinancialPayload 数据总线。
    现在支持在组装过程中自动合并股票名称。
    """

    def __init__(self, cache_dir: str = "./raw_data"):
        self.cache_dir = Path(cache_dir)
        # 初始化专门的下载器实例
        self.downloader = TushareDownloader(cache_dir=cache_dir)

        # --- 新增：初始化时即加载基础信息数据 ---
        # 仿照财务数据，如果本地没有则会自动下载，有则读取
        self.basic_info = self.downloader.download_stock_basic()
        # 构建一个 ts_code -> name 的快速映射字典，方便后续填充
        self.name_map = self.basic_info.set_index('ts_code')['name'].to_dict()

    def _get_raw_data(self, ts_code: str, table_name: str, force_download: bool) -> pd.DataFrame:
        """核心路由：决定是从本地 CSV 读取，还是调用下载器获取新数据"""
        file_path = self.cache_dir / f"{ts_code}_{table_name}.csv"

        if force_download or not file_path.exists():
            # 委托给 Downloader 进行网络请求和落盘
            return self.downloader.download_financials(ts_code, table_name)

        return pd.read_csv(file_path)

    def build_payload(self, ts_codes: List[str], force_download: bool = False) -> FinancialPayload:
        """
        组装数据总线。核心清洗（如过滤年报、去重）仅在内存中进行。
        自动为每条记录匹配并合并股票名称。
        """
        all_merged_data = []

        for code in ts_codes:
            # 1. 获取原始数据
            income = self._get_raw_data(code, 'income', force_download)
            balance = self._get_raw_data(code, 'balancesheet', force_download)

            if income.empty or balance.empty:
                print(f"  [Warning] 缺失 {code} 的数据，跳过组装。")
                continue

            # 2. 内存清洗与对齐
            income = income.drop_duplicates(subset=['end_date'], keep='first')
            balance = balance.drop_duplicates(subset=['end_date'], keep='first')

            # 合并利润表与资产负债表
            df_merged = pd.merge(income, balance, on=['ts_code', 'end_date'], how='outer')

            # --- 新增逻辑：通过映射字典合并股票名称 ---
            # 如果映射表中找不到对应的代码，则保留原代码作为占位符
            df_merged['name'] = df_merged['ts_code'].map(self.name_map).fillna(df_merged['ts_code'])

            # 过滤出年报
            df_merged['end_date'] = df_merged['end_date'].astype(str)
            df_merged = df_merged[df_merged['end_date'].str.endswith('1231')].copy()

            all_merged_data.append(df_merged)

        if not all_merged_data:
            return FinancialPayload(ts_codes=ts_codes)

        # 3. 组装终极数据立方体
        final_df = pd.concat(all_merged_data, ignore_index=True)
        final_df['year'] = pd.to_datetime(final_df['end_date']).dt.year

        # 将 'ts_code' 和 'year' 设为索引，'name' 留在列中方便随时调用
        final_df.set_index(['ts_code', 'year'], inplace=True)
        final_df.sort_index(inplace=True)

        return FinancialPayload(ts_codes=ts_codes, data=final_df)
    