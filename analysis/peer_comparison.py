"""
同行对比分析模块：对比分析同行业股票的财务数据
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Optional
from data_io.data_accessor import StockDataAccessor, PeerDataAccessor
from general import data_year, nan2zero
from config import ROOT_PATH


class PeerComparison:
    """
    同行对比分析类
    """
    
    def __init__(self, stock: str | int):
        """
        初始化同行对比分析器
        
        Parameters
        ----------
        stock : str or int
            股票代码或股票名称
        """
        self.accessor = StockDataAccessor(stock)
        self.peer_accessor = PeerDataAccessor(stock)
        self.ts_code = self.accessor.ts_code
        self.ts_name = self.accessor.ts_name
        
        # 加载基本信息
        self._load_basic_info()
    
    def _load_basic_info(self):
        """加载股票基本信息"""
        sb_path = ROOT_PATH / 'stock basic.csv'
        if not sb_path.exists():
            sb_path = ROOT_PATH / 'raw_data' / 'stock_basic.csv'
        sb = pd.read_csv(sb_path)
        self.list_date = np.array(sb[sb['name'] == self.ts_name]['list_date'])[0]
        self.industry = np.array(sb[sb['name'] == self.ts_name]['industry'])[0]
    
    def compare_indicator(
        self, 
        table_name: str, 
        column_name: str,
        report_period: Optional[int] = None
    ) -> pd.DataFrame:
        """
        对比同行业股票的指定指标
        
        Parameters
        ----------
        table_name : str
            表名
        column_name : str
            列名（中文）
        report_period : int, optional
            报告期（如20201231），如果为None则使用最新数据
        
        Returns
        -------
        pd.DataFrame
            对比结果，包含股票名称和指标值
        """
        result = []
        
        # 获取目标股票的指标
        target_data = self.accessor.get_annual_data(table_name)
        if report_period:
            target_value = target_data[target_data['报告期'] == report_period][column_name]
            if len(target_value) > 0:
                result.append({
                    '股票名称': self.ts_name,
                    '指标值': target_value.iloc[0],
                    '是否目标股票': True
                })
        else:
            target_value = target_data[column_name].iloc[0]
            result.append({
                '股票名称': self.ts_name,
                '指标值': target_value,
                '是否目标股票': True
            })
        
        # 获取同行股票的指标
        peer_data = self.peer_accessor.get_peer_data(table_name)
        
        for peer_name, peer_df in peer_data.items():
            if peer_name == self.ts_name:
                continue
            
            try:
                sb_path = ROOT_PATH / 'stock basic.csv'
                if not sb_path.exists():
                    sb_path = ROOT_PATH / 'raw_data' / 'stock_basic.csv'
                sb = pd.read_csv(sb_path)
                peer_list_date = np.array(sb[sb['name'] == peer_name]['list_date'])[0]
                # 注意：peer_df可能已经是中文列名，需要检查
                peer_annual = data_year(peer_df, peer_list_date)
                peer_annual = nan2zero(peer_annual)
                
                if report_period:
                    peer_value = peer_annual[peer_annual['报告期'] == report_period][column_name]
                    if len(peer_value) > 0:
                        result.append({
                            '股票名称': peer_name,
                            '指标值': peer_value.iloc[0],
                            '是否目标股票': False
                        })
                else:
                    if len(peer_annual) > 0:
                        peer_value = peer_annual[column_name].iloc[0]
                        result.append({
                            '股票名称': peer_name,
                            '指标值': peer_value,
                            '是否目标股票': False
                        })
            except Exception as e:
                continue
        
        df = pd.DataFrame(result)
        df = df.sort_values('指标值', ascending=False)
        return df
    
    def compare_multiple_indicators(
        self,
        indicators: List[Dict[str, str]],
        report_period: Optional[int] = None
    ) -> pd.DataFrame:
        """
        对比多个指标
        
        Parameters
        ----------
        indicators : list of dict
            指标列表，每个dict包含 'table_name' 和 'column_name'
        report_period : int, optional
            报告期
        
        Returns
        -------
        pd.DataFrame
            对比结果
        """
        result_dict = {'股票名称': []}
        
        # 初始化结果字典
        for ind in indicators:
            result_dict[f"{ind['table_name']}_{ind['column_name']}"] = []
        
        # 获取目标股票数据
        result_dict['股票名称'].append(self.ts_name)
        for ind in indicators:
            try:
                data = self.accessor.get_annual_data(ind['table_name'])
                if report_period:
                    value = data[data['报告期'] == report_period][ind['column_name']]
                    if len(value) > 0:
                        result_dict[f"{ind['table_name']}_{ind['column_name']}"].append(value.iloc[0])
                    else:
                        result_dict[f"{ind['table_name']}_{ind['column_name']}"].append(np.nan)
                else:
                    value = data[ind['column_name']].iloc[0]
                    result_dict[f"{ind['table_name']}_{ind['column_name']}"].append(value)
            except Exception as e:
                result_dict[f"{ind['table_name']}_{ind['column_name']}"].append(np.nan)
        
        # 获取同行数据
        for peer_name in self.peer_accessor.peer_names:
            if peer_name == self.ts_name:
                continue
            
            result_dict['股票名称'].append(peer_name)
            
            try:
                peer_accessor = StockDataAccessor(peer_name)
                for ind in indicators:
                    try:
                        data = peer_accessor.get_annual_data(ind['table_name'])
                        if report_period:
                            value = data[data['报告期'] == report_period][ind['column_name']]
                            if len(value) > 0:
                                result_dict[f"{ind['table_name']}_{ind['column_name']}"].append(value.iloc[0])
                            else:
                                result_dict[f"{ind['table_name']}_{ind['column_name']}"].append(np.nan)
                        else:
                            value = data[ind['column_name']].iloc[0]
                            result_dict[f"{ind['table_name']}_{ind['column_name']}"].append(value)
                    except Exception as e:
                        result_dict[f"{ind['table_name']}_{ind['column_name']}"].append(np.nan)
            except Exception as e:
                continue
        
        return pd.DataFrame(result_dict)
