import os
import tushare as ts
import pandas as pd
import numpy as np
from params import *
from scipy import optimize


def stock_basic():
    ts.set_token(token)
    pro = ts.pro_api()
    data = pro.stock_basic()
    data.to_csv(root_path + 'stock basic.csv')

    return data


def confirm_ts_code(param):
    basic_info = pd.read_csv(root_path + 'basic information.csv')
    ts_code = None
    try:
        int(param)
        if param[0] == ('0' or '3'):
            ts_code = param + '.SZ'
        elif param[0] == '6':
            ts_code = param + '.SH'
        elif param[0] == '8':
            ts_code = param + '.BJ'
    except ValueError:
        try:
            ts_code = np.array(basic_info[basic_info.name == param].ts_code)[0]
        except IndexError:
            ts_code = param
    if len(np.array(basic_info[basic_info.ts_code == ts_code])):
        return ts_code
    else:
        raise NameError('Please input correct param')


def fix_nan(table):
    for j in table.columns:
        for i in table.index:
            if pd.isna(table[j][i]) or table[j][i] is None:
                table.loc[i, j] = 0.0
    return table


def del_zero(table):
    for j in table.columns:
        if not np.array(table[j]).any():
            del table[j]
    return table


# def data_year(data_raw, list_date):
#     dt_year = pd.DataFrame()
#     for i in data_raw.iloc:
#         if str(i['end_date'])[4:] == '1231' and i['ann_date'] > list_date:
#             dt_year = dt_year.append(i)
#     return dt_year


def data_year(data_raw, list_date):
    mask = (
        data_raw['end_date'].astype(str).str[4:] == '1231'
    ) & (
        data_raw['ann_date'] > list_date
    )
    return data_raw.loc[mask].copy()


# class FinancialData(object):
#
#     def __init__(self, ts_code, save=False):
#         self.ts_code = ts_code
#         self.save = save
#         self.basic_info = pd.read_csv(root_path + 'basic information.csv')
#         self.stock_name = np.array(self.basic_info[self.basic_info.ts_code == ts_code].name)[0]
#
#     def income(self):
#         pro = ts.pro_api()
#         income = pro.income(ts_code=self.ts_code)
#         income.rename(columns=income_columns, inplace=True)
#         income = fix_nan(income)
#         income = income.drop_duplicates('报告期')
#         try:
#             income.to_csv(f'{root_path}various_stocks/{self.stock_name}/income.csv')
#         except FileNotFoundError:
#             os.makedirs(f'{root_path}various_stocks/{self.stock_name}')
#             income.to_csv(f'{root_path}various_stocks/{self.stock_name}/income.csv')
#         return income
#
#     def balance_sheet(self):
#         pro = ts.pro_api()
#         bala_sh = pro.balancesheet(ts_code=self.ts_code)
#         bala_sh.rename(columns=balance_sheet_columns, inplace=True)
#         bala_sh = fix_nan(bala_sh)
#         bala_sh = bala_sh.drop_duplicates('报告期')
#         try:
#             bala_sh.to_csv(f'{root_path}various_stocks/{self.stock_name}/balance_sheet.csv')
#         except FileNotFoundError:
#             os.makedirs(f'{root_path}various_stocks/{self.stock_name}')
#             bala_sh.to_csv(f'{root_path}various_stocks/{self.stock_name}/balance_sheet.csv')
#         return bala_sh
#
#     def cash_flow(self):
#         pro = ts.pro_api()
#         cash_flow = pro.cashflow(ts_code=self.ts_code)
#         cash_flow.rename(columns=cash_flow_columns, inplace=True)
#         cash_flow = fix_nan(cash_flow)
#         cash_flow = cash_flow.drop_duplicates('报告期')
#         try:
#             cash_flow.to_csv(f'{root_path}various_stocks/{self.stock_name}/cash_flow.csv')
#         except FileNotFoundError:
#             os.makedirs(f'{root_path}various_stocks/{self.stock_name}')
#             cash_flow.to_csv(f'{root_path}various_stocks/{self.stock_name}/cash_flow.csv')
#         return cash_flow
#
#     def financial_indicator(self):
#         pro = ts.pro_api()
#         fina_indicator = pro.fina_indicator(ts_code=self.ts_code)
#         fina_indicator.rename(columns=financial_indicator_columns, inplace=True)
#         fina_indicator = fix_nan(fina_indicator)
#         fina_indicator = fina_indicator.drop_duplicates('报告期')
#         if self.save:
#             try:
#                 fina_indicator.to_csv(f'{root_path}various_stocks/{self.stock_name}/financial_indicator.csv')
#             except FileNotFoundError:
#                 os.makedirs(f'{root_path}various_stocks/{self.stock_name}')
#                 fina_indicator.to_csv(f'{root_path}various_stocks/{self.stock_name}/financial_indicator.csv')
#         return fina_indicator
#
#     def main_business(self):
#         pro = ts.pro_api()
#         main_business = pro.fina_mainbz(ts_code=self.ts_code, type='P')
#         main_business.rename(columns=main_business_columns, inplace=True)
#         main_business = fix_nan(main_business)
#         main_business = main_business.drop_duplicates('报告期')
#         try:
#             main_business.to_csv(f'{root_path}various_stocks/{self.stock_name}/main_business.csv')
#         except FileNotFoundError:
#             os.makedirs(f'{root_path}various_stocks/{self.stock_name}')
#             main_business.to_csv(f'{root_path}various_stocks/{self.stock_name}/main_business.csv')
#         return main_business
#
#     def dividend(self):
#         pro = ts.pro_api()
#         dividend = pro.dividend(ts_code=self.ts_code)
#         dividend.rename(columns=dividend_columns, inplace=True)
#         dividend = fix_nan(dividend)
#         try:
#             dividend.to_csv(f'{root_path}various_stocks/{self.stock_name}/dividend.csv')
#         except FileNotFoundError:
#             os.makedirs(f'{root_path}various_stocks/{self.stock_name}')
#             dividend.to_csv(f'{root_path}various_stocks/{self.stock_name}/dividend.csv')
#         return dividend
#
#     def run_all(self):
#         self.income()
#         self.balance_sheet()
#         self.cash_flow()
#         self.financial_indicator()
#         self.main_business()
#         self.dividend()


class MarketData(object):

    def __init__(self, ts_code, date_range=None):
        self.ts_code = ts_code
        self.date_range = date_range
        self.basic_info = pd.read_csv('basic information.csv')
        self.stock_name = np.array(self.basic_info[self.basic_info.ts_code == ts_code].name)[0]

    def daily_indicator(self):
        pro = ts.pro_api()
        if not self.date_range:
            daily_indicator = pro.daily_basic(ts_code=self.ts_code)
        else:
            daily_indicator = pro.daily_basic(ts_code=self.ts_code, start_date=self.date_range[0],
                                              end_date=self.date_range[1])
        daily_indicator.rename(columns=daily_indicator_columns, inplace=True)
        daily_indicator = fix_nan(daily_indicator)
        try:
            daily_indicator.to_csv(f'various_stocks/{self.stock_name}/daily_indicator.csv')
        except FileNotFoundError:
            os.makedirs(f'various_stocks/{self.stock_name}')
            daily_indicator.to_csv(f'various_stocks/{self.stock_name}/daily_indicator.csv')
        return daily_indicator

    def EMA(self):
        print(self.stock_name)


# class BalanceSheet(object):
#
#     def __init__(self, ts_name):
#         self.ts_name = ts_name
#         bi = pd.read_csv('basic information.csv')
#         self.list_date = np.array(bi[bi['name'] == ts_name]['list_date'])[0]
#
#     def monetary_capital(self):
#         bs = pd.read_csv(f'various_stocks/{self.ts_name}/balance_sheet.csv')
#         bs_year = data_year(bs, self.list_date)
#         print(bs_year)


class Assessment(object):

    def __init__(self):
        pass


# class TenMinutesTest(object):
#
#     def __init__(self, ts_name):
#         self.ts_name = ts_name
#         bi = pd.read_csv('basic information.csv')
#         self.list_date = np.array(bi[bi['name'] == ts_name]['list_date'])[0]
#         self.fi_year = None
#         self.cf_year = None
#         self.income_year = None
#         self.bs_year = None
#
#         self.years = None
#         self.NP = None
#         self.NPYG = None
#         self.ONCF = None
#         self.ROE = None
#         self.EM = None
#         self.DE = None
#         self.TIE = None
#         self.CR = None
#         self.QR = None
#         self.debt = None
#         self.LEVYG = None
#         self.FCF = None
#         self.CB_equity = None
#
#         self.tmt = None
#
#     def __qualify_test(self):
#         pass
#
#     def __NP(self):
#         fina_indicator = pd.read_csv(f'various_stocks/{self.ts_name}/financial_indicator.csv')
#         self.fi_year = data_year(fina_indicator, self.list_date)
#         self.NP = self.fi_year['扣除非经常性损益后的净利润（扣非净利润）']
#         self.NPYG = self.fi_year['归属母公司股东的净利润-扣除非经常损益同比增长率(%)']
#         years = np.array(self.fi_year['报告期']) // 10000
#         years = np.array([int(i) for i in years])
#         self.years = pd.Series(years)
#
#     def __ONCF(self):
#         cash_flow = pd.read_csv(f'various_stocks/{self.ts_name}/cash_flow.csv')
#         self.cf_year = data_year(cash_flow, self.list_date)
#         self.ONCF = self.cf_year['经营活动产生的现金流量净额']
#
#     def __ROE(self):
#         self.ROE = self.fi_year['净资产收益率(扣除非经常损益)']
#
#     def __LEV(self):
#         self.EM = self.fi_year['权益乘数']
#         balance_sheet = pd.read_csv(f'various_stocks/{self.ts_name}/balance_sheet.csv')
#         self.bs_year = data_year(balance_sheet, self.list_date)
#         self.DE = self.bs_year['非流动负债合计'] / self.bs_year['股东权益合计(不含少数股东权益)']
#         self.DE = self.DE.map(lambda x: "%.4f" % x)
#         income = pd.read_csv(f'various_stocks/{self.ts_name}/income.csv')
#         self.income_year = data_year(income, self.list_date)
#         self.TIE = self.income_year['息税前利润'] / self.income_year['财务费用:利息费用']
#         self.TIE = self.TIE.map(lambda x: "%.4f" % x)
#         self.CR = self.fi_year['流动比率']
#         self.QR = self.fi_year['速动比率']
#
#     def __debt(self):
#         self.debt = self.fi_year['资产负债率']
#         self.LEVYG = (self.debt[:-1] - np.array(self.debt[1:])) / np.array(self.debt[1:]) * 100
#         self.LEVYG[len(self.LEVYG)] = None
#
#     def __FCF(self):
#         self.FCF = self.cf_year['经营活动产生的现金流量净额'] - self.cf_year['购建固定资产、无形资产和其他长期资产支付的现金']
#
#     def __other(self):
#         self.other = self.income_year['其他综合收益']
#
#     def __equity(self):
#         balance_sheet = pd.read_csv(f'various_stocks/{self.ts_name}/balance_sheet.csv')
#         dividend = pd.read_csv(f'various_stocks/{self.ts_name}/dividend.csv')
#         dividend = dividend[dividend['实施进度'] == '实施']
#         dividend = dividend.drop_duplicates('分红年度')
#         count = 1
#         for i in dividend.iloc:
#             count *= (1 + i['每股送转'])
#             temporary = balance_sheet[balance_sheet['报告期'] == i['分红年度']]
#             # print(balance_sheet[balance_sheet.loc[:, '报告期'].isin([i['分红年度']])])
#
#             try:
#                 index = balance_sheet[balance_sheet.loc[:, '报告期'].isin([i['分红年度']])].index[0]
#                 balance_sheet.loc[index, '期末总股本'] = np.array(temporary['期末总股本'] * count)[0]
#             except IndexError:
#                 break
#         CBE_bs_year = data_year(balance_sheet, self.list_date)
#         self.CB_equity = CBE_bs_year['期末总股本']
#
#     def run(self):
#         self.__qualify_test()
#         self.__NP()
#         self.__ONCF()
#         self.__ROE()
#         self.__LEV()
#         self.__debt()
#         self.__FCF()
#         self.__other()
#         self.__equity()
#
#         self.tmt = pd.DataFrame(list(zip(self.years, self.NP, self.NPYG, self.ONCF, self.ROE, self.EM, self.DE,
#                                          self.TIE, self.CR, self.QR, self.debt, self.LEVYG, self.FCF, self.CB_equity)))
#         self.tmt = self.tmt.rename(columns={0: '报告年度', 1: '加权扣非净利润', 2: '加权扣非净利润同比(%)', 3: '经营现金流',
#                                             4: '加权扣非净资产收益率(%)', 5: '权益乘数', 6: '权益负债率', 7: '已获利息倍数',
#                                             8: '流动比率', 9: '速动比率', 10: '资产负债率(%)', 11: '资产负债率增长(%)',
#                                             12: '自由现金流', 13: '后复权股本'})
#         self.tmt.index = np.flip(np.arange(self.tmt.shape[0]))
#         return self.tmt


def income_to_flow(ts_name):
    bi = pd.read_csv('basic information.csv')
    list_date = np.array(bi[bi['name'] == ts_name]['list_date'])[0]

    income = pd.read_csv('various_stocks/国投电力/income.csv')
    cash_flow = pd.read_csv('various_stocks/国投电力/cash_flow.csv')
    income_year = data_year(income, list_date)
    cf_year = data_year(cash_flow, list_date)

    years = np.array(income_year['报告期']) // 10000
    years = np.array([int(i) for i in years])
    net_income = income_year['净利润(含少数股东损益)']
    property_depreciation = cf_year['加:资产减值准备']
    credit_risk_loss = cf_year['信用减值损失']
    fix_depreciation_etc = cf_year['固定资产折旧、油气资产折耗、生产性生物资产折旧']
    use_asset_amortization = cf_year['使用权资产折旧']
    intangible_asset_amortization = cf_year['无形资产摊销']
    long_term_cost_amortization = cf_year['长期待摊费用摊销']
    unamortized_expense_reduce = cf_year['待摊费用减少']
    accrued_expense_increase = cf_year['预提费用增加']
    dispose_fix_etc_loss = cf_year['处置固定、无形资产和其他长期资产的损失']
    fix_scrap_loss = cf_year['固定资产报废损失']
    fair_value_loss = cf_year['公允价值变动损失']
    financial_cost = cf_year['财务费用']
    investment_loss = cf_year['投资损失']
    deferred_assets_reduce = cf_year['递延所得税资产减少']
    deferred_debt_increase = cf_year['递延所得税负债增加']
    inventory_reduce = cf_year['存货的减少']
    receivable_reduce = cf_year['经营性应收项目的减少']
    payable_increase = cf_year['经营性应付项目的增加']
    others = cf_year['其他']
    operating_cash_flow = cf_year['经营活动产生的现金流量净额']

    adjustment_table = pd.DataFrame(
        list(zip(years, net_income, property_depreciation, credit_risk_loss, fix_depreciation_etc,
                 use_asset_amortization, intangible_asset_amortization, long_term_cost_amortization,
                 unamortized_expense_reduce, accrued_expense_increase, dispose_fix_etc_loss, fix_scrap_loss,
                 fair_value_loss, financial_cost, investment_loss, deferred_assets_reduce, deferred_debt_increase,
                 inventory_reduce, receivable_reduce, payable_increase, others, operating_cash_flow))
    )
    adjustment_table = adjustment_table.rename(columns={
        0: '报告年度', 1: '净利润(含少数股东损益)', 2: '资产减值准备', 3: '信用减值损失', 4: '固定资产折旧、油气资产折耗、生产性生物资产折旧',
        5: '使用权资产折旧', 6: '无形资产摊销', 7: '长期待摊费用摊销', 8: '待摊费用减少', 9: '预提费用增加', 10: '处置固定、无形资产和其他长期资产的损失',
        11: '固定资产报废损失', 12: '公允价值变动损失', 13: '财务费用', 14: '投资损失', 15: '递延所得税资产减少',
        16: '递延所得税负债增加', 17: '存货的减少', 18: '经营性应收项目的减少', 19: '经营性应付项目的增加', 20: '其他', 21: '经营活动产生的现金流量净额'
    })

    count = 0
    x = np.zeros(adjustment_table.shape[0])
    for index, row in adjustment_table.iteritems():
        if count and adjustment_table.shape[1] - count != 1:
            x += row
        count += 1
    x = np.around(x, 2)

    adjustment_table.index = np.flip(np.arange(adjustment_table.shape[0]))

    return adjustment_table


class Peer(object):

    def __init__(self, ts_name):
        self.bi = pd.read_csv('basic information.csv')
        self.industry = np.array(self.bi[self.bi['name'] == ts_name]['industry'])[0]
        self.peer_table = self.bi[self.bi['industry'] == self.industry]

    def compare_rapidly(self):
        name = self.peer_table['name'].iloc[0]
        print(name)
        tmt = TenMinutesTest(name)
        indicators = tmt.run()
        y = indicators.iloc[0]
        for name in self.peer_table['name']:
            tmt = TenMinutesTest(name)
            indicators = tmt.run()
            y = y.append(indicators.iloc[0], axis=1)
        print(y)


if __name__ == '__main__':
    pd.set_option('display.max_columns', None)
    pd.set_option('display.max_rows', None)
    np.set_printoptions(threshold=10000)
    ts.set_token(token)

    # ts_code = confirm_ts_code('工商银行')
    # db = pro.daily_basic(ts_code=ts_code)
    # db.rename(columns=daily_indicator_columns, inplace=True)
    # print(np.sum(np.array([db['股息率（TTM）（%）'][0: 1250] > 4])))

    # basic_info = pd.read_csv('basic information.csv')
    # ts_codes = []
    # j = 0
    # for i in range(len(basic_info['ts_code'])):
    #     print(i)
    #     ts_code = basic_info['ts_code'][i]
    #     if ts_code[0] == '0' or ts_code[0:2] == '60':
    #         if not j % 200 and j:
    #             time.sleep(61)
    #         j += 1
    #         db = pro.daily_basic(ts_code=ts_code)
    #         # db.rename(columns=daily_indicator_columns, inplace=True)
    #         if len(db['dv_ratio']) >= 2500 and np.sum(np.array([db['dv_ratio'][0: 2500] >= 4])) >= 1250:
    #             # print(np.array([db['股息率（TTM）（%）'][0: 1000] > 5]).all())
    #             print(ts_code)
    #             ts_codes.append(ts_code)
    # ts_codes = np.array(ts_codes)
    # np.save('10 years dividend ratio above 4.npy', ts_codes)

    di = np.load('general information/10 years dividend ratio above 4.npy')
    print(di)
