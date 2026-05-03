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

name = '*ST巴士'
ts_code, ts_name = code_name(name)
df = pro.fina_indicator(ts_code=ts_code)
df_year = data_year(df, 20100101)
print(df_year)

a = np.load(root_path + 'list_515.npy')
print(a)
