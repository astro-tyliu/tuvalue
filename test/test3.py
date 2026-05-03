import pandas as pd
import tushare as ts
from params import *
from module import *


pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)
np.set_printoptions(threshold=10000)
ts.set_token(token)
pro = ts.pro_api()

code = ['601658.SH', '000001.SZ', '600036.SH', '601128.SH']
result = pd.DataFrame()
for i in code:
    df = pro.balancesheet(ts_code=i, period='20211231')
    result = result.append(df)
result.index = list('1234')
result = result.rename(index={"1": '邮储银行', "2": '平安银行', "3": '招商银行', "4": '常熟银行'}, columns=balance_sheet_columns)
result = fix_nan(result)
result = del_zero(result)
result.to_csv('D:/个人资料/work/投资/银行/部分银行资产负债表.csv', encoding='utf_8_sig')
print(result)
