import os
from pathlib import Path
import pandas as pd
import tushare as ts


class TushareDownloader:
    """
    专门负责与 Tushare API 交互的数据下载器。
    所有下载的数据都会以原始格式落地保存为 CSV 文件。
    """

    def __init__(self, cache_dir: str = "./raw_data"):
        token = os.getenv("TUSHARE_TOKEN")
        if not token:
            raise ValueError("未设置 TUSHARE_TOKEN，请检查环境变量或 .env 文件。")
        ts.set_token(token)
        self.pro = ts.pro_api()

        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def download_stock_basic(self, filename: str = "stock_basic.csv", overwrite: bool = False) -> pd.DataFrame:
        """
        下载全市场 A 股的基础信息（如名称、行业、上市日期等）。

        Parameters
        ----------
        filename : str
            保存的文件名
        overwrite : bool
            如果本地已有该文件，是否强制覆盖下载

        Returns
        -------
        pd.DataFrame
            返回基础信息的 DataFrame
        """
        out_path = self.cache_dir / filename

        if out_path.exists() and not overwrite:
            print(f"  [Local] 发现本地缓存 {filename}，跳过下载。")
            return pd.read_csv(out_path)

        print("  [Network] 正在从 Tushare 下载全市场基础股票信息 (stock_basic)...")
        # 直接调用接口，默认返回所有常用字段（对应你提供的截图数据）
        df = self.pro.stock_basic()

        if not df.empty:
            df.to_csv(out_path, index=False, encoding="utf-8-sig")

        return df

    def download_financials(self, ts_code: str, table_name: str) -> pd.DataFrame:
        """
        下载单只股票的特定财务报表。

        Parameters
        ----------
        ts_code : str
            股票代码，如 '000858.SZ'
        table_name : str
            表名，目前支持 'income' 和 'balancesheet'

        Returns
        -------
        pd.DataFrame
            下载的原始财务数据 DataFrame
        """
        print(f"  [Network] 正在从 Tushare 下载 {ts_code} 的 {table_name}...")

        if table_name == 'income':
            df = self.pro.income(ts_code=ts_code, fields='ts_code,end_date,total_revenue,n_income')
        elif table_name == 'balancesheet':
            df = self.pro.balancesheet(ts_code=ts_code,
                                       fields='ts_code,end_date,total_assets,total_hldr_eqy_exc_min_int')
        else:
            raise ValueError(f"暂不支持下载报表类型: {table_name}")

        if not df.empty:
            file_path = self.cache_dir / f"{ts_code}_{table_name}.csv"
            df.to_csv(file_path, index=False, encoding="utf-8-sig")

        return df
    