import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from params import *
from general import *


class TenMinutesTest(object):
    """
    10分钟测试
    """

    def __init__(self, stock, year=None):
        self.ts_code, self.ts_name = code_name(stock)
        self.sb = pd.read_csv(f'{root_path}stock basic.csv')
        self.list_date = np.array(self.sb[self.sb['name'] == self.ts_name]['list_date'])[0]
        if not year:
            bs = pd.read_csv(f'{root_path}various_stocks/{self.ts_name}/balancesheet.csv')
            bs_year = data_year(bs, self.list_date)
            self.year = bs_year.shape[0]
        else:
            self.year = year
        years = {'years': [i for i in np.arange(int(self.list_date // 1e4) + self.year - 1,
                                                int(self.list_date // 1e4) - 1, -1)]}
        self.years = years
        self.report_year = pd.DataFrame(years)
        self._np = pd.DataFrame(years)
        self.npyg = pd.DataFrame(years)
        self.oncf = pd.DataFrame(years)
        self.roe = pd.DataFrame(years)
        self.em = pd.DataFrame(years)
        self.de = pd.DataFrame(years)
        self.tie = pd.DataFrame(years)
        self.cr = pd.DataFrame(years)
        self.qr = pd.DataFrame(years)
        self.debt = pd.DataFrame(years)
        self.levyg = pd.DataFrame(years)
        self.fcf = pd.DataFrame(years)
        self.other = pd.DataFrame(years)

    def with_peer(self):
        industry = np.array(self.sb[self.sb['name'] == self.ts_name]['industry'])[0]
        peer_table = self.sb[self.sb['industry'] == industry]
        for index, row in peer_table.iterrows():
            print(row['name'])
            self.get_indicator(row['name'])
        self._np.index = self.years['years']
        self._np.drop('years', axis=1, inplace=True)

        self.oncf.index = self.years['years']
        self.oncf.drop('years', axis=1, inplace=True)

        self.roe.index = self.years['years']
        self.roe.drop('years', axis=1, inplace=True)

        self.em.index = self.years['years']
        self.em.drop('years', axis=1, inplace=True)

        self.de.index = self.years['years']
        self.de.drop('years', axis=1, inplace=True)

        self.cr.index = self.years['years']
        self.cr.drop('years', axis=1, inplace=True)

        self.qr.index = self.years['years']
        self.qr.drop('years', axis=1, inplace=True)

        self.fcf.index = self.years['years']
        self.fcf.drop('years', axis=1, inplace=True)

        self.other.index = self.years['years']
        self.other.drop('years', axis=1, inplace=True)

    def get_indicator(self, peer_name):
        list_date = np.array(self.sb[self.sb['name'] == peer_name]['list_date'])[0]
        if list_date // 1e4 == 2021:
            return
        if list_date // 1e4 <= 2021 - self.year:
            list_date = self.list_date // 1e4 * 1e4 + 1231
        try:
            fi = pd.read_csv(f'{root_path}various_stocks/{peer_name}/fina_indicator.csv')
        except FileNotFoundError:
            return
        cf = pd.read_csv(f'{root_path}various_stocks/{peer_name}/cashflow.csv')
        bs = pd.read_csv(f'{root_path}various_stocks/{peer_name}/balancesheet.csv')
        income = pd.read_csv(f'{root_path}various_stocks/{peer_name}/income.csv')
        fi_year = data_year(fi, list_date)
        cf_year = data_year(cf, list_date)
        bs_year = data_year(bs, list_date)
        income_year = data_year(income, list_date)

        # self.report_year = bs_year.end_date // 1e4

        self._np = pd.concat([self._np, pd.DataFrame({peer_name: np.array(fi_year['profit_dedt'])})], axis=1)  # 扣非净利润
        # self.npyg = fi_year['dt_netprofit_yoy']  # 归属母公司股东的净利润-扣除非经常损益同比增长率(%)

        self.oncf = pd.concat([self.oncf, pd.DataFrame({peer_name: np.array(cf_year['n_cashflow_act'])})],
                              axis=1)  # 经营活动产生的现金流量净额

        self.roe = pd.concat([self.roe, pd.DataFrame({peer_name: np.array(fi_year['roe_dt'])})],
                             axis=1)  # 净资产收益率(扣除非经常损益)
        self.em = pd.concat([self.em, pd.DataFrame({peer_name: np.array(fi_year['assets_to_eqt'])})], axis=1)  # 权益乘数
        de = bs_year['total_ncl'] / bs_year['total_hldr_eqy_exc_min_int']
        self.de = pd.concat([self.de, pd.DataFrame({peer_name: np.array(de.map(lambda x: "%.4f" % x))})],
                            axis=1)  # 权益负债率
        # tie = income_year['ebit'] / income_year['fin_exp_int_exp']
        # self.tie = tie.map(lambda x: "%.4f" % x)  # 已获利息倍数
        self.cr = pd.concat([self.cr, pd.DataFrame({peer_name: np.array(fi_year['current_ratio'])})], axis=1)  # 流动比率
        self.qr = pd.concat([self.qr, pd.DataFrame({peer_name: np.array(fi_year['quick_ratio'])})], axis=1)  # 速动比率

        # self.debt = fi_year['debt_to_assets']  # 资产负债率
        # self.levyg = (self.debt[:-1] - np.array(self.debt[1:])) / np.array(self.debt[1:]) * 100
        # self.levyg[len(self.levyg)] = None  # 资产负债率增长率

        self.fcf = pd.concat([self.fcf, pd.DataFrame(
            {peer_name: np.array(cf_year['n_cashflow_act'] - cf_year['c_pay_acq_const_fiolta'])})], axis=1)  # 自由现金流

        self.other = pd.concat([self.other, pd.DataFrame({peer_name: np.array(income_year['oth_compr_income'])})],
                               axis=1)  # 其他综合收益

    def figure(self):
        while True:
            sets = {
                'table': ['全部', '营业利润及其增长率', '经营活动现金流', '财务杠杆与资产健康状况', '自由现金流', '其他综合收益'],
            }
            sets = pd.DataFrame(sets)
            print(sets)
            opt = input('请输入您想要下载的表格对应的索引，若要下载多个表格，不同索引用空格隔开：')
            if opt == 'n':
                break
            opt = np.array(opt.split(' '))
            opt = np.delete(opt, np.where(opt == ''))
            opt = np.unique(opt)
            opt = np.array([int(opt[i]) for i in range(len(opt))])

            if 1 in opt:
                total = np.zeros(self.year)
                re_norm = np.zeros(self.year)
                count = 0
                is_nan_last = None
                for i in np.flip(np.arange(self.year)):
                    count_false = pd.isna(self._np.iloc[i]).value_counts()
                    count_false = count_false[False]
                    is_nan = pd.isna(self._np.iloc[i])
                    summary = self._np.iloc[i][is_nan == False]
                    total[i] = summary.sum()
                    count, count_false, re_norm, is_nan, is_nan_last, total = self._re_norm(
                        i, self._np, count, count_false, re_norm, is_nan, is_nan_last, total)
                times = total[-1] / self._np[self.ts_name].iloc[-1]
                total_normal = total / (times * re_norm)
                fig, axes = plt.subplots(figsize=(12, 8))
                axes.plot(self._np.index, total_normal / 1e8, label='行业总（加权扣非)净利润（已归一化）')
                axes.plot(self._np.index, self._np[self.ts_name] / 1e8, label=f'{self.ts_name}（加权扣非)净利润')
                axes.scatter(self._np.index, total_normal / 1e8)
                axes.scatter(self._np.index, self._np[self.ts_name] / 1e8)
                axes.axhline(color='k')
                axes.set_title('加权扣非净利润（亿元）', fontsize=18)
                axes.set_xlabel('年度', fontsize=14)
                axes.set_ylabel('加权扣非净利润（亿元）', fontsize=14)
                axes.legend(fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

                fig, axes = plt.subplots(figsize=(12, 8))
                axes.barh(self._np.columns, self._np.iloc[0] / 1e8)
                axes.set_title('最近一年度加权扣非净利润（亿元）', fontsize=18)
                axes.set_xlabel('加权扣非净利润（亿元）', fontsize=14)
                axes.set_ylabel('上市公司', fontsize=14)
                axes.axhline(self.ts_name, color='k')
                axes.axvline(self._np.iloc[0].mean() / 1e8, color='red', label='平均值')
                axes.legend(fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

            if 2 in opt:
                total = np.zeros(self.year)
                re_norm = np.zeros(self.year)
                count = 0
                is_nan_last = None
                for i in np.flip(np.arange(self.year)):
                    count_false = pd.isna(self.oncf.iloc[i]).value_counts()
                    count_false = count_false[False]
                    is_nan = pd.isna(self.oncf.iloc[i])
                    summary = self.oncf.iloc[i][is_nan == False]
                    total[i] = summary.sum()
                    count, count_false, re_norm, is_nan, is_nan_last, total = self._re_norm(
                        i, self.oncf, count, count_false, re_norm, is_nan, is_nan_last, total)
                times = total[-1] / self.oncf[self.ts_name].iloc[-1]
                print(re_norm)
                print(times)
                total_normal = total / (times * re_norm)
                print(total)
                print(total_normal)
                fig, axes = plt.subplots(figsize=(12, 8))
                axes.plot(self.oncf.index, total_normal / 1e8, label='行业经营活动产生的现金流量净额（已归一化）')
                axes.plot(self.oncf.index, self.oncf[self.ts_name] / 1e8, label=f'{self.ts_name}经营活动产生的现金流量净额')
                axes.scatter(self.oncf.index, total_normal / 1e8)
                axes.scatter(self.oncf.index, self.oncf[self.ts_name] / 1e8)
                axes.axhline(color='k')
                axes.set_title('经营活动产生的现金流量净额（亿元）', fontsize=18)
                axes.set_xlabel('年度', fontsize=14)
                axes.set_ylabel('经营活动产生的现金流量净额（亿元）', fontsize=14)
                axes.legend(fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

                fig, axes = plt.subplots(figsize=(12, 8))
                axes.barh(self.oncf.columns, self.oncf.iloc[0] / 1e8)
                axes.set_title('最近一年度经营活动产生的现金流量净额（亿元）', fontsize=18)
                axes.set_xlabel('经营活动产生的现金流量净额（亿元）', fontsize=14)
                axes.set_ylabel('上市公司', fontsize=14)
                axes.axhline(self.ts_name, color='k')
                axes.axvline(self.oncf.iloc[0].mean() / 1e8, color='red', label='平均值')
                axes.legend(fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

            if 3 in opt:
                fig, axes = plt.subplots(figsize=(12, 8))
                axes.plot(self.roe.index, self.roe[self.ts_name])
                axes.scatter(self.roe.index, self.roe[self.ts_name])
                axes.axhline(color='k')
                axes.set_title(f'{self.ts_name}净资产收益率', fontsize=18)
                axes.set_xlabel('年度', fontsize=14)
                axes.set_ylabel('净资产收益率(%)', fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()
                fig, axes = plt.subplots(figsize=(12, 8))
                axes.barh(self.roe.columns, self.roe.iloc[0])
                axes.set_title('最近一年度净资产收益率', fontsize=18)
                axes.set_xlabel('净资产收益率(%)', fontsize=14)
                axes.set_ylabel('上市公司', fontsize=14)
                axes.axhline(self.ts_name, color='k')
                axes.axvline(self.roe.iloc[0].mean(), color='red', label='平均值')
                axes.axvline(self.roe.iloc[0].median(), color='y', label='中位数')
                axes.legend(fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

                fig, axes = plt.subplots(figsize=(12, 8))
                axes.plot(self.em.index, self.em[self.ts_name])
                axes.scatter(self.em.index, self.em[self.ts_name])
                axes.axhline(color='k')
                axes.set_title(f'{self.ts_name}权益乘数', fontsize=18)
                axes.set_xlabel('年度', fontsize=14)
                axes.set_ylabel('权益乘数', fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()
                fig, axes = plt.subplots(figsize=(12, 8))
                axes.barh(self.em.columns, self.em.iloc[0])
                axes.set_title('最近一年度权益乘数', fontsize=18)
                axes.set_xlabel('权益乘数', fontsize=14)
                axes.set_ylabel('上市公司', fontsize=14)
                axes.axhline(self.ts_name, color='k')
                axes.axvline(self.em.iloc[0].mean(), color='red', label='平均值')
                axes.axvline(self.em.iloc[0].median(), color='y', label='中位数')
                axes.legend(fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

                fig, axes = plt.subplots(figsize=(12, 8))
                axes.plot(self.cr.index, self.cr[self.ts_name])
                axes.scatter(self.cr.index, self.cr[self.ts_name])
                axes.axhline(color='k')
                axes.set_title(f'{self.ts_name}流动比率', fontsize=18)
                axes.set_xlabel('年度', fontsize=14)
                axes.set_ylabel('流动比率', fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()
                fig, axes = plt.subplots(figsize=(12, 8))
                axes.barh(self.cr.columns, self.cr.iloc[0])
                axes.set_title('最近一年度流动比率', fontsize=18)
                axes.set_xlabel('流动比率', fontsize=14)
                axes.set_ylabel('上市公司', fontsize=14)
                axes.axhline(self.ts_name, color='k')
                axes.axvline(self.cr.iloc[0].mean(), color='red', label='平均值')
                axes.axvline(self.cr.iloc[0].median(), color='y', label='中位数')
                axes.legend(fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

                fig, axes = plt.subplots(figsize=(12, 8))
                axes.plot(self.qr.index, self.qr[self.ts_name])
                axes.scatter(self.qr.index, self.qr[self.ts_name])
                axes.axhline(color='k')
                axes.set_title(f'{self.ts_name}速动比率', fontsize=18)
                axes.set_xlabel('年度', fontsize=14)
                axes.set_ylabel('速动比率', fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()
                fig, axes = plt.subplots(figsize=(12, 8))
                axes.barh(self.qr.columns, self.qr.iloc[0])
                axes.set_title('最近一年度速动比率', fontsize=18)
                axes.set_xlabel('速动比率', fontsize=14)
                axes.set_ylabel('上市公司', fontsize=14)
                axes.axhline(self.ts_name, color='k')
                axes.axvline(self.qr.iloc[0].mean(), color='red', label='平均值')
                axes.axvline(self.qr.iloc[0].median(), color='y', label='中位数')
                axes.legend(fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

            if 4 in opt:
                fig, axes = plt.subplots(figsize=(12, 8))
                axes.plot(self.oncf.index, self.oncf[self.ts_name] / 1e8, label='经营活动产生的现金流量净额')
                axes.plot(self.fcf.index, self.fcf[self.ts_name] / 1e8, label='自由现金流')
                axes.scatter(self.oncf.index, self.oncf[self.ts_name] / 1e8)
                axes.scatter(self.fcf.index, self.fcf[self.ts_name] / 1e8)
                axes.axhline(color='k')
                axes.set_title(f'{self.ts_name}自由现金流（亿元）', fontsize=18)
                axes.set_xlabel('年度', fontsize=14)
                axes.set_ylabel('自由现金流（亿元）', fontsize=14)
                axes.legend()
                plt.tick_params(labelsize=14)
                plt.show()

                fig, axes = plt.subplots(figsize=(12, 8))
                axes.barh(self.fcf.columns, self.fcf.iloc[0] / 1e8)
                axes.set_title('自由现金流（亿元）', fontsize=18)
                axes.set_xlabel('自由现金流（亿元）', fontsize=14)
                axes.set_ylabel('上市公司', fontsize=14)
                axes.axhline(self.ts_name, color='k')
                axes.axvline(self.fcf.iloc[0].mean() / 1e8, color='red', label='平均值')
                axes.axvline(self.fcf.iloc[0].median() / 1e8, color='y', label='中位数')
                axes.legend(fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

            if 5 in opt:
                fig, axes = plt.subplots(figsize=(12, 8))
                axes.plot(self._np.index, self._np[self.ts_name] / 1e8, label='（加权扣非)净利润')
                axes.plot(self.other.index, self.other[self.ts_name] / 1e8, label='其它综合收益')
                axes.scatter(self._np.index, self._np[self.ts_name] / 1e8)
                axes.scatter(self.other.index, self.other[self.ts_name] / 1e8)
                axes.axhline(color='k')
                axes.set_title(f'{self.ts_name}其它综合收益（亿元）', fontsize=18)
                axes.set_xlabel('年度', fontsize=14)
                axes.set_ylabel('其它综合收益（亿元）', fontsize=14)
                plt.tick_params(labelsize=14)
                plt.show()

    def _re_norm(self, i, data, count, count_false, re_norm, is_nan, is_nan_last, total):
        if not count:
            count = count_false
            re_norm[i] = 1
            is_nan_last = is_nan
        elif count < count_false:
            summary_from_last = data.iloc[i][is_nan_last == False]
            print(summary_from_last)
            re_norm[i] = re_norm[i + 1] * total[i] / summary_from_last.sum()
            is_nan_last = is_nan
        else:
            re_norm[i] = re_norm[i + 1]
            is_nan_last = is_nan
        return count, count_false, re_norm, is_nan, is_nan_last, total
