from general import *
from params import *
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import tushare as ts


__all__ = ['Analysis']


class Analysis(object):

    def __init__(self, stock, update_market=False):
        self.ts_code, self.ts_name = code_name(stock)
        self.sb = pd.read_csv(f'{root_path}stock basic.csv')
        self.list_date = np.array(self.sb[self.sb['name'] == self.ts_name]['list_date'])[0]
        bs = pd.read_csv(root_path + f'various_stocks/{self.ts_name}/balancesheet.csv')
        income = pd.read_csv(root_path + f'various_stocks/{self.ts_name}/income.csv')
        cf = pd.read_csv(root_path + f'various_stocks/{self.ts_name}/cashflow.csv')
        self.bs_year = data_year(bs, self.list_date)
        self.bs_year = nan2zero(self.bs_year)
        self.income_year = data_year(income, self.list_date)
        self.income_year = nan2zero(self.income_year)
        self.cf_year = data_year(cf, self.list_date)
        self.cf_year = nan2zero(self.cf_year)
        years = self.bs_year.end_date // 1e4
        num = np.array([years.iloc[0] - self.list_date // 1e4 + 1, self.bs_year.shape[0], self.income_year.shape[0],
                        self.cf_year.shape[0]])
        self.num_min = int(np.min(num))
        self.years = years.astype(int)
        self.years = self.years.iloc[:self.num_min]
        self.bs_year = self.bs_year.iloc[:self.num_min]
        self.income_year = self.income_year.iloc[:self.num_min]
        self.cf_year = self.cf_year.iloc[:self.num_min]
        self.fina_indicator = pd.read_csv(root_path + f'various_stocks/{self.ts_name}/fina_indicator.csv')
        self.fina_indicator = data_year(self.fina_indicator, self.list_date)
        self.fina_indicator = nan2zero(self.fina_indicator)
        self.fina_indicator = self.fina_indicator.iloc[:self.num_min]
        self.cash_increase_with_share = None

        self.peer_list = np.load(root_path + f'various stocks/{self.ts_name}/peer_list.npy', allow_pickle=True)
        if update_market:
            temp = pd.DataFrame()
            temp['code'] = self.peer_list
            market = np.array([])
            for i in self.peer_list:
                pro = ts.pro_api()
                df = pro.daily_basic(ts_code=i)
                df = df.iloc[0]
                market = np.append(market, df.total_mv)
            temp['market'] = market
            temp.sort_values('market', inplace=True, ascending=False)
            np.save(root_path + f'various stocks/{self.ts_name}/peer_list.npy', np.array(temp['code']), allow_pickle=True)
            self.peer_list = np.array(temp['code'])

        self.macro_data = pd.read_csv(root_path + f'various stocks/万科A/data/macro data.csv', low_memory=False, index_col=0)

    def fitness(self):

        debts2assets = self.bs_year.total_liab / self.bs_year.total_assets
        interest_debts2assets = self.fina_indicator.interestdebt / self.bs_year.total_assets
        interest_debts2equity = self.fina_indicator.interestdebt / self.bs_year.total_hldr_eqy_exc_min_int
        data_list = [['资产负债率', debts2assets], ['有息资产负债率', interest_debts2assets]]
        right_axis = [['有息负债/归属股东权益', interest_debts2equity]]
        self.__plot('1_资产负债率', data_list, '比例', right_axis, '比例')

        cash = np.array([])
        for i in range(self.cf_year.shape[0]):
            if not self.cf_year.c_cash_equ_end_period.iloc[i]:
                cash = np.append(cash, self.cf_year.end_bal_cash.iloc[i])
            else:
                cash = np.append(cash, self.cf_year.c_cash_equ_end_period.iloc[i])
        short_debts2money = self.bs_year.total_cur_liab / cash
        interest_debts2money = self.fina_indicator.interestdebt / cash
        data_list = [['流动负债/现金的期末余额', short_debts2money], ['有息负债/现金的期末余额', interest_debts2money]]
        self.__plot('2_偿债能力', data_list, '比例')

        notes2total_revenue = self.bs_year.notes_receiv / self.bs_year.total_hldr_eqy_exc_min_int
        accounts2total_revenue = self.bs_year.accounts_receiv / self.bs_year.total_hldr_eqy_exc_min_int
        long2total_revenue = self.bs_year.lt_rec / self.bs_year.total_hldr_eqy_exc_min_int
        other2total_revenue = self.bs_year.oth_rcv_total / self.bs_year.total_hldr_eqy_exc_min_int
        data_list = [['应收票据/归属股东权益', notes2total_revenue], ['应收账款/归属股东权益', accounts2total_revenue],
                     ['长期应收款/归属股东权益', long2total_revenue], ['其他应收款/归属股东权益', other2total_revenue]]
        right_axis = [['全部应收款/归属股东权益', notes2total_revenue + accounts2total_revenue +
                      long2total_revenue + other2total_revenue]]
        self.__plot('3_回款能力', data_list, '比例', right_axis, '比例')

        prepayment2revenue = self.bs_year.prepayment / self.income_year.revenue
        prepayment2cost = self.bs_year.prepayment / self.income_year.oper_cost
        data_list = [['预付账款/营业收入', prepayment2revenue], ['预付账款/营业成本', prepayment2cost]]
        prepayment2net_capitals = self.bs_year.prepayment / self.bs_year.total_hldr_eqy_inc_min_int
        right_axis = [['预付账款/净资产', prepayment2net_capitals]]
        self.__plot('4_预付款项', data_list, '比例', right_axis, '比例')

        inventory2current_assets = self.bs_year.inventories / self.bs_year.total_cur_assets
        data_list = [['存货/流动资产', inventory2current_assets]]
        self.__plot('5_存货情况', data_list, '比例')

        # biological_assets2non_current_assets = self.bs_year.produc_bio_assets / self.bs_year.total_nca
        # data_list = [['生产性生物资产/非流动资产', biological_assets2non_current_assets]]
        biological_assets2net_capitals = self.bs_year.produc_bio_assets / self.bs_year.total_cur_assets
        data_list = [['生产性生物资产/净资产', biological_assets2net_capitals]]
        self.__plot('6_生产性生物资产情况', data_list, '比例')

        # total_construction2non_current_assets = self.bs_year.cip_total / self.bs_year.total_nca
        # construction2non_current_assets = self.bs_year.cip / self.bs_year.total_nca
        # data_list = [['在建工程总和（包括工程物资）/非流动资产', total_construction2non_current_assets],
        #              ['在建工程/非流动资产', construction2non_current_assets]]
        total_construction2net_capitals = self.bs_year.cip_total / self.bs_year.total_cur_assets
        construction2net_capitals = self.bs_year.cip / self.bs_year.total_cur_assets
        data_list = [['在建工程总和（包括工程物资）/净资产', total_construction2net_capitals],
                     ['在建工程/净资产 ', construction2net_capitals]]
        self.__plot('7_在建工程与工程物资', data_list, '比例')

        intangible2net_capitals = self.bs_year.intan_assets / self.bs_year.total_cur_assets
        goodwill2net_capitals = self.bs_year.goodwill / self.bs_year.total_cur_assets
        data_list = [['无形资产/非流动资产', intangible2net_capitals], ['商誉/非流动资产', goodwill2net_capitals]]
        right_axis = [['无形资产（包括商誉）/净资产', intangible2net_capitals + goodwill2net_capitals]]
        self.__plot('8_无形资产与商誉', data_list, '比例', right_axis, '比例')

        deferred_assets2non_current_assets = self.bs_year.lt_amor_exp / self.bs_year.total_nca
        data_list = [['长期待摊费用/非流动资产', deferred_assets2non_current_assets]]
        self.__plot('9_长期待摊费用', data_list, '比例')

        deferred_tax_assets2non_current_assets = self.bs_year.defer_tax_assets / self.bs_year.total_nca
        deferred_tax_debts2non_current_debts = self.bs_year.defer_tax_liab / self.bs_year.total_ncl
        data_list = [['递延所得税资产/非流动资产', deferred_tax_assets2non_current_assets],
                     ['递延所得税负债/非流动负债', deferred_tax_debts2non_current_debts]]
        self.__plot('10_递延所得税资产与递延所得税负债', data_list, '比例')

        other_current_assets2current_assets = self.bs_year.oth_cur_assets / self.bs_year.total_cur_assets
        other_current_debts2current_debts = self.bs_year.oth_cur_liab / self.bs_year.total_cur_liab
        data_list = [['其他流动资产/流动资产', other_current_assets2current_assets],
                     ['其他流动负债/流动负债', other_current_debts2current_debts]]
        self.__plot('11_其他流动资产与其他流动负债', data_list, '比例')

        invest = self.bs_year.trad_asset + self.bs_year.htm_invest + self.bs_year.fa_avail_for_sale + \
            self.bs_year.lt_eqt_invest + self.bs_year.pur_resale_fa + self.bs_year.invest_real_estate
        invest2total_assets = invest / self.bs_year.total_assets
        # 投资相关资产包括交易性金融资产、持有至到期投资、可供出售金融资产、长期股权投资、投资性房地产
        data_list = [['投资相关资产/总资产', invest2total_assets]]
        self.__plot('12_投资相关资产', data_list, '比例')

        tangibles = self.bs_year.fix_assets_total + self.bs_year.cip_total
        receivables = self.bs_year.notes_receiv + self.bs_year.accounts_receiv + self.bs_year.lt_rec + \
            self.bs_year.oth_rcv_total
        tangibles2total_assets = tangibles / self.bs_year.total_assets
        receivables2total_assets = receivables / self.bs_year.total_assets
        data_list = [['有形资产/总资产', tangibles2total_assets], ['应收/总资产', receivables2total_assets],
                     ['投资相关资产/总资产', invest2total_assets]]
        self.__plot('13_总体资产结构', data_list, '比例')

        profits2total_assets = (self.income_year.total_revenue - self.income_year.total_cogs) / tangibles
        data_list = [['（营业总收入-营业总成本）/有形资产', profits2total_assets]]
        self.__plot('14_资产类型', data_list, '比例')

        comp_bs = pd.read_csv(root_path + f'various_stocks/{self.ts_name}/balancesheet.csv')
        comp_bs_year = data_year(comp_bs, 0)
        comp_bs_year = nan2zero(comp_bs_year)
        salaries = self.bs_year.payroll_payable - np.array(comp_bs_year.payroll_payable.iloc[1:self.bs_year.shape[0] + 1]) + \
            self.cf_year.c_paid_to_for_empl
        salaries2profits = self.income_year.n_income / salaries
        data_list = [['净利润/员工薪酬', salaries2profits]]
        self.__plot('15_用人成本', data_list, '比例')

        expenses = self.income_year.sell_exp + self.income_year.admin_exp + self.income_year.fin_exp
        expenses2gross_profits = expenses / (self.income_year.revenue - self.income_year.oper_cost)
        rd2gross_profits = self.income_year.rd_exp / (self.income_year.revenue - self.income_year.oper_cost)
        gross_profits = (self.income_year.revenue - self.income_year.oper_cost) / self.income_year.revenue
        data_list = [['费用率（三费）', expenses2gross_profits], ['研发费用率', rd2gross_profits]]
        right_data_list = [['毛利率', gross_profits]]
        self.__plot('16_费用率', data_list, '比例', right_data_list, '比例')

        # operating_cash_flow2net_profits = self.cf_year.n_cashflow_act / self.income_year.n_income
        # data_list = [['经营现金流净额/净利润', operating_cash_flow2net_profits]]
        # # self.__plot('现金水平', data_list, '比例')

        daily_basic = pd.read_csv(root_path + f'various_stocks/{self.ts_name}/daily_basic.csv')
        dividend = pd.read_csv(root_path + f'various_stocks/{self.ts_name}/dividend.csv')
        dividend_new = pd.DataFrame()
        for i in dividend.iloc:
            if i.pay_date:
                dividend_new = dividend_new.append(i)
        share = np.zeros(self.cf_year.shape[0])
        count = 0
        for i in self.cf_year.iloc:
            year = i.end_date // 1e4
            part = dividend_new[dividend_new['pay_date'] // 1e4 == year]
            if not part.shape[0]:
                share[count] = 0
                count += 1
            else:
                count2 = 0
                for j in part.iloc:
                    total_capital = daily_basic[daily_basic['trade_date'] == j.pay_date]['total_share'] * 1e4
                    share[count] += total_capital * part.iloc[count2].cash_div_tax
                    count2 += 1
                count += 1
        share = np.flip(share)
        self.cash_increase_with_share = self.cf_year.n_incr_cash_cash_equ + share
        data_list = [['经营活动产生的现金流量净额', self.cf_year.n_cashflow_act / 1e8],
                     ['投资活动产生的现金流量净额', self.cf_year.n_cashflow_inv_act / 1e8],
                     ['筹资活动产生的现金流量净额', self.cf_year.n_cash_flows_fnc_act / 1e8],
                     ['现金及现金等价物净增加额', self.cf_year.n_incr_cash_cash_equ / 1e8],
                     ['现金及现金等价物净增加额（加上分红）', self.cash_increase_with_share / 1e8]]
        self.__plot('17_现金流肖像', data_list, '亿元')

        data_list = [['经营活动产生的现金流量净额', self.cf_year.n_cashflow_act / 1e8],
                     ['净利润', self.income_year.n_income / 1e8]]
        right_axis = [['经营现金流/净利润', self.cf_year.n_cashflow_act / self.income_year.n_income]]
        self.__plot('18_收益现金水平', data_list, '亿元', right_axis, '比例')

        # data_list = [['销售商品、提供劳务收到的现金', self.cf_year.c_fr_sale_sg / 1e8],
        #              ['营业收入', self.income_year.revenue / 1e8]]
        # self.__plot('应收现金水平', data_list, '亿元')

        data_list = [['经营活动产生的现金流量净额', self.cf_year.n_cashflow_act / 1e8],
                     ['投资活动现金流出小计', self.cf_year.stot_out_inv_act / 1e8],
                     ['扩张情况', (self.cf_year.c_pay_acq_const_fiolta + self.cf_year.n_disp_subs_oth_biz) / 1e8],
                     ['投资活动现金流入小计', self.cf_year.stot_inflows_inv_act / 1e8],
                     ['收缩情况', (self.cf_year.n_recp_disp_fiolta + self.cf_year.n_recp_disp_sobu) / 1e8]]
        self.__plot('19_企业发展状况', data_list, '亿元')

        # data_list = [['现金的期末余额', self.cf_year.end_bal_cash / 1e8],
        #              ['有息负债', interest_debts / 1e8]]
        # self.__plot('20_现金负债比', data_list, '亿元')

        free_cash1 = self.cf_year.free_cashflow
        free_cash2 = self.cf_year.n_cashflow_act - self.cf_year.c_pay_acq_const_fiolta - \
            self.cf_year.n_disp_subs_oth_biz
        free_cash3 = self.cf_year.n_cashflow_act + self.cf_year.n_recp_disp_fiolta + self.cf_year.n_recp_disp_sobu - \
            self.cf_year.c_pay_acq_const_fiolta - self.cf_year.n_disp_subs_oth_biz
        free_cash4 = self.cf_year.n_cashflow_act - self.cf_year.prov_depr_assets - self.cf_year.depr_fa_coga_dpba - \
            self.cf_year.amort_intang_assets - self.cf_year.lt_amort_deferred_exp - self.cf_year.decr_deferred_exp - \
            self.cf_year.incr_acc_exp - self.cf_year.loss_disp_fiolta - self.cf_year.loss_scr_fa
        data_list = [['算法1：自带', free_cash1 / 1e8],
                     ['算法2：经营现金流-固定资产等和取得子公司等支出', free_cash2 / 1e8],
                     ['算法3：经营现金流-固定资产等和取得子公司等净支出', free_cash3 / 1e8],
                     ['算法4：经营现金流-折旧摊销等维持生产所需的费用', free_cash4 / 1e8],
                     ['经营活动产生的现金流量净额', self.cf_year.n_cashflow_act / 1e8]]
        # temp = np.flip(np.array(free_cash4))
        # np.save(f'{root_path}various stocks/{self.ts_name}/free_cash4.npy', temp)
        self.__plot('20_自由现金流', data_list, '亿元')

        data_list = [['营业总收入', self.income_year.total_revenue / 1e8],
                     ['加权扣非净利润', self.fina_indicator.profit_dedt / 1e8],
                     ['自由现金流：经营现金流-折旧摊销等维持生产所需的费用', free_cash4 / 1e8],
                     ['现金及现金等价物净增加额（加上分红）', self.cash_increase_with_share / 1e8]]
        right_axis = [['加权扣非ROE', self.fina_indicator.roe_dt / 1e2]]
        self.__plot('21_盈利能力', data_list, '亿元', right_axis, '比例')

        data_list = [['营业总收入', self.income_year.total_revenue / 1e8]]
        profits_rate = (self.income_year.total_revenue - self.income_year.total_cogs) / self.income_year.total_revenue
        right_axis = [['总营业利润率', profits_rate]]
        self.__plot('22_营收能力', data_list, '亿元', right_axis, '比例')

    def peer(self):
        report_period = 20201231
        temp = pd.DataFrame()

        peer_names = np.array([])
        peer_debt_to_assets = np.array([])
        peer_accounts_payable2assets = np.array([])
        peer_contract_liabilities2assets = np.array([])
        peer_other_payable2assets = np.array([])

        for p in self.peer_list:
            _, p_name = code_name(p)
            peer_names = np.append(peer_names, p_name)
            p_bs = pd.read_csv(root_path + f'various_stocks/{p_name}/balancesheet.csv')
            bs_year = data_year(p_bs, self.list_date)
            bs_year = nan2zero(bs_year)

            debt_to_assets = bs_year[bs_year.end_date == report_period].total_liab.iloc[0] / \
                bs_year[bs_year.end_date == report_period].total_assets.iloc[0]
            peer_debt_to_assets = np.append(peer_debt_to_assets, debt_to_assets)

            accounts_payable2assets = bs_year[bs_year.end_date == report_period].acct_payable.iloc[0] / \
                bs_year[bs_year.end_date == report_period].total_assets.iloc[0]
            peer_accounts_payable2assets = np.append(peer_accounts_payable2assets, accounts_payable2assets)

            contract_liabilities2assets = bs_year[bs_year.end_date == report_period].contract_liab.iloc[0] / \
                bs_year[bs_year.end_date == report_period].total_assets.iloc[0]
            peer_contract_liabilities2assets = np.append(peer_contract_liabilities2assets, contract_liabilities2assets)

            other_payable2assets = bs_year[bs_year.end_date == report_period].oth_payable.iloc[0] / \
                bs_year[bs_year.end_date == report_period].total_assets.iloc[0]
            peer_other_payable2assets = np.append(peer_other_payable2assets, other_payable2assets)

        temp['name'] = peer_names

        temp['debt2assets'] = peer_debt_to_assets
        self.__plot_barh(temp['name'], temp['debt2assets'], '资产负债率', '1_资产负债率')

        temp['accounts_payable2assets'] = peer_accounts_payable2assets
        self.__plot_barh(temp['name'], temp['accounts_payable2assets'], '应付账款占总资产比', '2_应付账款占总资产比')

        temp['contract_liabilities2assets'] = peer_contract_liabilities2assets
        self.__plot_barh(temp['name'], temp['contract_liabilities2assets'], '合同负债占总资产比', '3_合同负债占总资产比')

        temp['other_payable2assets'] = peer_other_payable2assets
        self.__plot_barh(temp['name'], temp['other_payable2assets'], '其他应付款（除去应付股利和利息）占总资产比', '3_其他应付款（除去应付股利和利息）占总资产比')

        total_revenue_list = []
        year_list = []
        fig, ax = plt.subplots(figsize=(12, 8))
        for p in self.peer_list:
            _, p_name = code_name(p)
            p_income = pd.read_csv(root_path + f'various_stocks/{p_name}/income.csv')
            list_date = np.array(self.sb[self.sb['name'] == p_name]['list_date'])[0]
            if list_date < self.list_date:
                list_date = self.list_date
            income_year = data_year(p_income, list_date)
            income_year = nan2zero(income_year)
            ax.plot(income_year.ann_date // 1e4, income_year.revenue, label=p_name)
            print(p_name)
            # growth_rate = (np.array(income_year.revenue.iloc[:-1]) - np.array(income_year.revenue.iloc[1:])) / \
            #     np.array(income_year.revenue.iloc[1:])
            # growth_rate = np.flip(growth_rate)
            total_revenue_list.append(np.array(income_year.revenue.iloc[:len(self.years)]))
            year_list.append(len(np.array(income_year.revenue.iloc[:len(self.years)])))
        year_list = np.array(year_list)
        ax.legend()
        plt.plot()
        plt.show()

        peer_total_revenue = np.zeros(len(self.years - 1))
        times = 1
        peer_total_revenue[-1] = np.sum([total_revenue_list[j][-1] for j in np.where(year_list == len(self.years))[0]])
        for i in np.flip(np.arange(len(self.years) - 1)):
            summary = np.sum([total_revenue_list[int(j)][i] for j in np.where(year_list > i)[0]]) / times
            summary2 = np.sum([total_revenue_list[int(j)][i] for j in np.where(year_list > i + 1)[0]]) / times
            times *= summary / summary2
            print(summary, i)
            peer_total_revenue[i] = summary / times
        growth_rate = (np.array(self.income_year.revenue.iloc[:-1]) - np.array(self.income_year.revenue.iloc[1:])) / \
            np.array(self.income_year.revenue.iloc[1:])
        peer_growth_rate = (peer_total_revenue[:-1] - peer_total_revenue[1:]) / peer_total_revenue[1:]
        data_list = [[f'{self.ts_name}营业收入', self.income_year.revenue / 1e8], ['部分同行总营业收入', peer_total_revenue / 1e8]]
        right_axis = [[f'{self.ts_name}营业收入增长率', growth_rate], ['部分同行总营业收入增长率', peer_growth_rate]]
        self.__plot('营业收入同行比较', data_list, '亿元', right_axis, '比例')

    def macro(self):
        t = self.macro_data['房地产开发企业资产总计(亿元)'].iloc[-1] * 1e8 / self.bs_year.total_assets.iloc[-1]
        norm_macro_data = self.macro_data['房地产开发企业资产总计(亿元)'] * 1e8 / t
        data_list = [['行业总资产', norm_macro_data], ['公司总资产', self.bs_year.total_assets.iloc[1:]]]
        self.__plot('M1_行业总资产', data_list, '亿元')

    def character_index(self):
        data_list = [['经营与投资活动产生的现金流量净额', (self.cf_year.n_cashflow_act + self.cf_year.n_cashflow_inv_act) / 1e8],
                     ['筹资活动产生的现金流量净额', self.cf_year.n_cash_flows_fnc_act / 1e8],
                     ['现金及现金等价物净增加额', self.cf_year.n_incr_cash_cash_equ / 1e8],
                     ['现金及现金等价物净增加额（加上分红）', self.cash_increase_with_share / 1e8]]
        self.__plot('C1_现金流肖像', data_list, '亿元')

    def other(self):
        growth_rate_income = np.array([])
        growth_rate_profit = np.array([])
        growth_rate_income = np.append(growth_rate_income, np.inf)
        growth_rate_profit = np.append(growth_rate_profit, np.inf)
        for i in range(self.num_min - 1):
            diff_rate_income = (np.sort(self.income_year.revenue)[i + 1] - np.sort(self.income_year.revenue)[i]) / \
                               np.sort(self.income_year.revenue)[i]
            growth_rate_income = np.append(growth_rate_income, diff_rate_income)
            diff_rate_profit = (
                    (np.sort(self.fina_indicator.profit_dedt)[i + 1] - np.sort(self.fina_indicator.profit_dedt)[i]) /
                    np.sort(self.fina_indicator.profit_dedt)[i])
            growth_rate_profit = np.append(growth_rate_profit, diff_rate_profit)
        data_list = [['营业收入增长率', np.sort(growth_rate_income)],
                     ['加权扣非净利润增长率', np.sort(growth_rate_profit)]]
        self.__plot('O2_增收增利水平', data_list, '比例')

    def __plot(self, title, data_list, ylabel, *right_axis):
        L = len(data_list[0][1][:self.num_min])
        fig, ax = plt.subplots(figsize=(12, 8))
        for i in range(len(data_list)):
            ax.plot(self.years[self.num_min - L:], data_list[i][1][:self.num_min], label=data_list[i][0])
            ax.scatter(self.years[self.num_min - L:], data_list[i][1][:self.num_min])
        # ax.axhline(color='k')
        # ax.axhline(1, color='k')
        ax.set_title(title)
        ax.set_xlabel('年度', fontsize=14)
        ax.set_ylabel(ylabel, fontsize=14)
        ax.legend(loc=2, fontsize=14, framealpha=0)
        if not right_axis:
            right_axis = []
        if right_axis:
            axr = ax.twinx()
            for j in range(len(right_axis[0])):
                end = len(right_axis[0][j][1])
                axr.plot(self.years[:end], right_axis[0][j][1], linestyle='--', label=right_axis[0][j][0])
                axr.scatter(self.years[:end], right_axis[0][j][1], marker='*')
            axr.set_ylabel(right_axis[1], fontsize=14)
            axr.legend(loc=1, fontsize=14, framealpha=0)
        try:
            plt.savefig(f'{root_path}various stocks/{self.ts_name}/figure/{title}.png')
        except FileNotFoundError:
            os.makedirs(f'{root_path}various stocks/{self.ts_name}/figure')
            plt.savefig(f'{root_path}various stocks/{self.ts_name}/figure/{title}.png')
        # plt.show()
        plt.close()

    def __plot_barh(self, x_data, y_data, label, title):
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.barh(x_data, y_data, label=label)
        ax.legend()
        ax.set_title(title)
        try:
            plt.savefig(f'{root_path}various stocks/{self.ts_name}/peer/{title}.png')
        except FileNotFoundError:
            os.makedirs(f'{root_path}various stocks/{self.ts_name}/peer')
            plt.savefig(f'{root_path}various stocks/{self.ts_name}/peer/{title}.png')
        # plt.show()
        plt.close()
