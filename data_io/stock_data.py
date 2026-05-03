import pandas as pd
import numpy as np
import tushare as ts
import os
from params import *
from general import *


class FinancialData(object):

    def __init__(self, stock):
        self.ts_code, self.ts_name = code_name(stock)

    def download(self, table=None):
        if not table:
            sets = {
                'table': ['全部', '利润表', '资产负债表', '现金流量表', '财务指标数据', '主营业务构成', '分红送股数据', '业绩快报', '每日指标'],
                'order': ['all', 'income', 'balancesheet', 'cashflow', 'fina_indicator', 'fina_mainbz', 'dividend',
                          'express', 'daily_basic']
            }
            sets = pd.DataFrame(sets)
            print(sets)
            # opt = input('请输入您想要下载的表格对应的索引，若要下载多个表格，不同索引用空格隔开：')
            opt = '0'
            opt = np.array(opt.split(' '))
            opt = np.delete(opt, np.where(opt == ''))
            opt = np.unique(opt)
            opt = np.array([int(opt[i]) for i in range(len(opt))])
            if 0 in opt:
                select = np.array(sets.order)
                select = select[1:]
            else:
                select = np.array([])
                for loc in opt:
                    select = np.append(select, sets.order.loc[loc])
            pro = ts.pro_api()
            for order in select:
                print(f'{root_path}various_stocks/{self.ts_name}/{order}.csv')
                data_table = eval(f'pro.{order}')(ts_code=self.ts_code)
                data_table = nan2zero(data_table)
                try:
                    data_table = data_table.drop_duplicates('end_date')
                except KeyError:
                    data_table = data_table.drop_duplicates('trade_date')
                try:
                    data_table.to_csv(f'{root_path}various_stocks/{self.ts_name}/{order}.csv')
                except FileNotFoundError:
                    os.makedirs(f'{root_path}various_stocks/{self.ts_name}')
                    data_table.to_csv(f'{root_path}various_stocks/{self.ts_name}/{order}.csv')
