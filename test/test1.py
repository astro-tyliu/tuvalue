import pandas as pd
import tushare as ts
import matplotlib.pyplot as plt
from data_io.download_data import *
from params import *
import numpy as np
from general import *
import time


pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)
np.set_printoptions(threshold=10000)
ts.set_token(token)
pro = ts.pro_api()
plt.rcParams['font.sans-serif'] = ['SimHei']  # 显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 这两行需要手动设置


# bd = BasicData(root_path)
# bd.stock_basic()
sb = pd.read_csv(root_path + 'stock basic.csv')
list_515 = np.array([])
C = 0
judge = 0
for index, row in sb.iterrows():
    ts_code = row.ts_code
    count = 0
    if ts_code[0] == '0' or ts_code[:2] == '60':
        ts_code, ts_name = code_name(ts_code)
        list_date = row.list_date
        if int(list_date) // 1e4 >= 2017:
            continue
        df = pro.fina_indicator(ts_code=ts_code)
        C += 1
        if not C % 79:
            time.sleep(60)
        df_year = data_year(df, int(list_date))
        df_year = df_year.drop_duplicates('end_date')
        for index2, row2 in df_year.iterrows():
            if row2.roe_dt < 15:
                break
            count += 1
            if count >= 5:
                break
        if count >= 5:
            print(ts_code, ts_name)
            list_515 = np.append(list_515, ts_name)

np.save(root_path + 'list_515.npy', list_515)
