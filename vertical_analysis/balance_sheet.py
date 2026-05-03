"""
1、先看资产、负债和权益（注重纵向分析）
2、分析经营性负债、分配性负债和融资性负债（注重纵向分析）
3、分析有息负债和无息负债（注重纵向分析）
4、分析有息负债率，包括期限和利率（注重横向分析）
5、分析生产资产/总资产（包括当年税前利润总额/生产资产）；应收/总资产；货币资金/有息负债；非主业资产/总资产。（注重横向分析）
"""


from general import *
from params import *
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


__all__ = ['BalanceSheet']


class BalanceSheet(object):

    def __init__(self, stock):
        self.ts_code, self.ts_name = code_name(stock)
        self.sb = pd.read_csv(f'{root_path}stock basic.csv')
        self.list_date = np.array(self.sb[self.sb['name'] == self.ts_name]['list_date'])[0]
        bs = pd.read_csv(root_path + f'various_stocks/{self.ts_name}/balancesheet.csv')
        self.bs_year = data_year(bs, self.list_date)
        self.bs_year = nan2zero(self.bs_year)
        years = self.bs_year.end_date // 1e4
        self.years = years.astype(int)

    def overall(self):
        total_assets = self.bs_year.total_assets
        total_equities = self.bs_year.total_hldr_eqy_inc_min_int
        leverage = total_assets / total_equities

        fig, ax = plt.subplots(figsize=(12, 8))
        ax.plot(self.years, total_assets / 1e8, color='blue', label='总资产')
        ax.scatter(self.years, total_assets / 1e8, color='blue')
        ax.axhline(color='k')
        ax.set_xlabel('年度', fontsize=14)
        ax.set_ylabel('总资产（亿元）', fontsize=14)
        ax.legend(loc=0, fontsize=14)
        axr = ax.twinx()
        axr.plot(self.years, leverage, color='red', label='财务杠杆比率')
        axr.scatter(self.years, leverage, color='red')
        axr.axhline(color='k')
        axr.set_ylabel('财务杠杆比率', fontsize=14)
        axr.legend(loc=4, fontsize=14)
        plt.show()

    def debt(self):
        liability_with_interest = self.bs_year.st_borr + self.bs_year.lt_borr + self.bs_year.bond_payable
        liability_ratio = self.bs_year.total_liab / self.bs_year.total_assets
        lwi_ratio = liability_with_interest / self.bs_year.total_assets

        fig, ax = plt.subplots(figsize=(12, 8))
        ax.plot(self.years, liability_ratio * 100, color='blue', label='负债率')
        ax.scatter(self.years, liability_ratio * 100, color='blue')
        ax.plot(self.years, lwi_ratio * 100, color='red', label='有息负债率')
        ax.scatter(self.years, lwi_ratio * 100, color='red')
        ax.axhline(color='k')
        ax.set_xlabel('年度', fontsize=14)
        ax.set_ylabel('比率(%)', fontsize=14)
        ax.legend(loc=0, fontsize=14)
        plt.show()

    def assets(self):
        tangible_assets = self.bs_year.fix_assets + self.bs_year.cip + self.bs_year.const_materials
        tangible_assets_ratio = tangible_assets / self.bs_year.total_assets
        total_receivable = self.bs_year.oth_receiv + self.bs_year.accounts_receiv_bill + self.bs_year.div_receiv \
            + self.bs_year.int_receiv + self.bs_year.lt_rec
        total_receivable_ratio = total_receivable / self.bs_year.total_assets
        liability_with_interest = self.bs_year.st_borr + self.bs_year.lt_borr + self.bs_year.bond_payable
        money_assets_ratio = self.bs_year.money_cap / liability_with_interest
        non_main_assets = self.bs_year.trad_asset + self.bs_year.deriv_assets + self.bs_year.oth_eqt_tools \
            + self.bs_year.invest_real_estate  # “其他权益工具投资”丢失
        non_main_assets_ratio = non_main_assets / self.bs_year.total_assets

        income = pd.read_csv(root_path + f'various_stocks/{self.ts_name}/income.csv')
        income_year = data_year(income, self.list_date)
        print(income_year)

        fig, axes = plt.subplots(2, 2, figsize=(12, 8))
        axes[0, 0].plot(self.years, tangible_assets_ratio * 100, label='有形资产/总资产')
        axes[0, 0].scatter(self.years, tangible_assets_ratio * 100)
        # axes[0, 0].plot(self.years, lwi_ratio, color='red', label='有息负债率')
        # axes[0, 0].scatter(self.years, lwi_ratio, color='red')
        axes[0, 0].axhline(color='k')
        axes[0, 0].set_xlabel('年度', fontsize=14)
        axes[0, 0].set_ylabel('比率(%)', fontsize=14)
        axes[0, 0].legend(loc=0, fontsize=14)
        # axr = axes[0, 0].twinx()
        # axr.plot(self.years, leverage, color='red', label='财务杠杆比率')
        # axr.scatter(self.years, leverage, color='red')
        # axr.axhline(color='k')
        # axr.set_ylabel('财务杠杆比率', fontsize=14)
        # axr.legend(loc=4, fontsize=14)

        axes[0, 1].plot(self.years, total_receivable_ratio * 100, label='应收/总资产')
        axes[0, 1].scatter(self.years, total_receivable_ratio * 100)
        axes[0, 1].axhline(color='k')
        axes[0, 1].set_xlabel('年度', fontsize=14)
        axes[0, 1].set_ylabel('比率(%)', fontsize=14)
        axes[0, 1].legend(loc=0, fontsize=14)

        axes[1, 0].plot(self.years, money_assets_ratio * 100, label='货币资金/有息负债')
        axes[1, 0].scatter(self.years, money_assets_ratio * 100)
        axes[1, 0].axhline(color='k')
        axes[1, 0].set_xlabel('年度', fontsize=14)
        axes[1, 0].set_ylabel('比率(%)', fontsize=14)
        axes[1, 0].legend(loc=0, fontsize=14)

        axes[1, 1].plot(self.years, non_main_assets_ratio * 100, label='非主业资产/总资产')
        axes[1, 1].scatter(self.years, non_main_assets_ratio * 100)
        axes[1, 1].axhline(color='k')
        axes[1, 1].set_xlabel('年度', fontsize=14)
        axes[1, 1].set_ylabel('比率(%)', fontsize=14)
        axes[1, 1].legend(loc=0, fontsize=14)
        plt.show()
