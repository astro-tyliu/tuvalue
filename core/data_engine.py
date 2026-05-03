import os
from pathlib import Path
import pandas as pd
import tushare as ts
from typing import List
from .payload import FinancialPayload


class DataEngine:
    """
    Handles Tushare data ingestion, local caching, and MultiIndex alignment.
    """

    def __init__(self, cache_dir: str = "./raw_data"):
        token = os.getenv("TUSHARE_TOKEN")
        if not token:
            raise ValueError("TUSHARE_TOKEN not set. Please check your .env file.")
        ts.set_token(token)
        self.pro = ts.pro_api()

        # 确保缓存目录存在
        # TODO: 手动创建目录
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _fetch_and_save(self, ts_code: str, table_name: str) -> pd.DataFrame:
        """从 Tushare 下载原始数据，并原样保存到本地 CSV"""
        print(f"  [Network] Downloading {table_name} for {ts_code} from Tushare...")

        if table_name == 'income':
            df = self.pro.income(ts_code=ts_code, fields='ts_code,end_date,total_revenue,n_income')
        elif table_name == 'balancesheet':
            df = self.pro.balancesheet(ts_code=ts_code,
                                       fields='ts_code,end_date,total_assets,total_hldr_eqy_exc_min_int')
        else:
            raise ValueError(f"Unsupported table: {table_name}")

        # 原始数据原样保存
        if not df.empty:
            file_path = self.cache_dir / f"{ts_code}_{table_name}.csv"
            df.to_csv(file_path, index=False, encoding="utf-8-sig")

        return df

    def _get_raw_data(self, ts_code: str, table_name: str, force_download: bool) -> pd.DataFrame:
        """核心路由：决定是从本地读，还是去 Tushare 抓"""
        file_path = self.cache_dir / f"{ts_code}_{table_name}.csv"

        # 如果强制下载，或者本地文件不存在，则触发下载
        if force_download or not file_path.exists():
            return self._fetch_and_save(ts_code, table_name)

        # 否则，直接读取本地原始数据
        # print(f"  [Local] Reading {table_name} for {ts_code} from cache...")
        return pd.read_csv(file_path)

    def build_payload(self, ts_codes: List[str], force_download: bool = False) -> FinancialPayload:
        """
        构建数据总线。这是用户调用的主入口。
        控制参数 force_download 决定了是否覆盖本地缓存。
        """
        all_merged_data = []

        # TODO: 下载基础数据，然后同时支持输入股票代码和股票名称。self._fetch_and_save()也要一块修改

        for code in ts_codes:
            # 1. 获取原始数据 (基于 force_download 参数决定走网络还是走本地)
            # TODO: 需要的表格应从外部传入，
            income = self._get_raw_data(code, 'income', force_download)
            balance = self._get_raw_data(code, 'balancesheet', force_download)

            if income.empty or balance.empty:
                print(f"  Warning: Missing data for {code}, skipping.")
                continue

            # 2. 内存中的清洗与对齐 (绝不污染本地存的原始文件)
            # 去重：Tushare同一期报表可能有更正公告，保留第一次或最后一次
            income = income.drop_duplicates(subset=['end_date'], keep='first')
            balance = balance.drop_duplicates(subset=['end_date'], keep='first')

            # 外连接合并
            df_merged = pd.merge(income, balance, on=['ts_code', 'end_date'], how='outer')

            # 过滤出年报
            df_merged['end_date'] = df_merged['end_date'].astype(str)
            df_merged = df_merged[df_merged['end_date'].str.endswith('1231')].copy()

            all_merged_data.append(df_merged)

        if not all_merged_data:
            return FinancialPayload(ts_codes=ts_codes)

        # 3. 组装终极数据立方体 (The Data Cube)
        final_df = pd.concat(all_merged_data, ignore_index=True)
        final_df['year'] = pd.to_datetime(final_df['end_date']).dt.year

        final_df.set_index(['ts_code', 'year'], inplace=True)
        final_df.sort_index(inplace=True)

        return FinancialPayload(ts_codes=ts_codes, data=final_df)
