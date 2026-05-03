import numpy as np
import pandas as pd
import tushare as ts
from params import *
from module import *
import time


pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)
np.set_printoptions(threshold=10000)
ts.set_token(token)
pro = ts.pro_api()

industry = '银行'
data = pd.read_csv('../stock basic.csv')
code = data[data.industry == industry].ts_code
balancesheet = pd.DataFrame()
income = pd.DataFrame()
cashflow = pd.DataFrame()
fina_indicator = pd.DataFrame()
fina_mainbz = pd.DataFrame()
count = 0
for i in code:
    df1 = pro.balancesheet(ts_code=i, end_type=4, start_date='20200101', end_date='20220501')
    df1 = df1.drop_duplicates('end_date')
    df1 = df1.iloc[:3]
    balancesheet = balancesheet.append(df1)

    df2 = pro.income(ts_code=i, end_type=4, start_date='20200101', end_date='20220501')
    df2 = df2.drop_duplicates('end_date')
    df2 = df2.iloc[:3]
    income = income.append(df2)

    df3 = pro.cashflow(ts_code=i, end_type=4, start_date='20200101', end_date='20220501')
    df3 = df3.drop_duplicates('end_date')
    df3 = df3.iloc[:3]
    cashflow = cashflow.append(df3)

    df4 = pro.fina_indicator(ts_code=i, end_type=4, start_date='20190101', end_date='20220501')
    df4 = df4.drop_duplicates('end_date')
    dft = df4[df4.end_date == '20211231']
    dft = dft.append(df4[df4.end_date == '20201231'])
    dft = dft.append(df4[df4.end_date == '20191231'])
    fina_indicator = fina_indicator.append(dft)

    df5 = pro.fina_mainbz(ts_code=i, end_type=4, start_date='20200101', end_date='20220501')
    df5 = df5.drop_duplicates('end_date')
    df5 = df5.iloc[:3]
    fina_mainbz = fina_mainbz.append(df5)

    count += 1
    print(i)
    if not count % 20:
        time.sleep(61)

index = []
for i in list(data[data.industry == industry].name):
    index.append(i + '21')
    index.append(i + '20')
    index.append(i + '19')

# balancesheet = balancesheet.drop_duplicates('ts_code')
balancesheet.index = index
balancesheet = balancesheet.rename(columns=balance_sheet_columns)
balancesheet = fix_nan(balancesheet)
balancesheet = del_zero(balancesheet)
balancesheet.to_csv('同行资产负债表.csv', encoding='utf_8_sig')

# income = income.drop_duplicates('ts_code')
income.index = index
income = income.rename(columns=income_columns)
income = fix_nan(income)
income = del_zero(income)
income.to_csv('同行利润表.csv', encoding='utf_8_sig')

# cashflow = cashflow.drop_duplicates('ts_code')
cashflow.index = index
cashflow = cashflow.rename(columns=cash_flow_columns)
cashflow = fix_nan(cashflow)
cashflow = del_zero(cashflow)
cashflow.to_csv('同行现金流量表.csv', encoding='utf_8_sig')

# fina_indicator = fina_indicator.drop_duplicates('ts_code')
fina_indicator.index = index
fina_indicator = fina_indicator.rename(columns=financial_indicator_columns)
fina_indicator = fix_nan(fina_indicator)
fina_indicator = del_zero(fina_indicator)
fina_indicator.to_csv('同行财务指标数据.csv', encoding='utf_8_sig')

# fina_mainbz = fina_mainbz.drop_duplicates('ts_code')
fina_mainbz.index = index
fina_mainbz = fina_mainbz.rename(columns=main_business_columns)
fina_mainbz = fix_nan(fina_mainbz)
fina_mainbz = del_zero(fina_mainbz)
fina_mainbz.to_csv('同行主营业务构成.csv', encoding='utf_8_sig')
