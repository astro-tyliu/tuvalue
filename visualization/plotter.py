"""
可视化模块：统一的绘图接口
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Union, Any
from config import ROOT_PATH


# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# Y 轴单位对应的除数（原始数据为“元”，除以该数得到对应单位）
Y_UNIT_DIVISOR = {
    '元': 1,
    '百万元': 1e6,
    '亿元': 1e8,
    '百亿元': 1e10,
}


class FinancialPlotter:
    """
    财务数据绘图器
    """
    
    def __init__(self, stock_name: str, output_dir: Optional[Path] = None):
        """
        初始化绘图器
        
        Parameters
        ----------
        stock_name : str
            股票名称
        output_dir : Path, optional
            输出目录，默认保存到 various_stocks/{stock_name}/figures/
        """
        self.stock_name = stock_name
        
        if output_dir is None:
            self.output_dir = ROOT_PATH / "various_stocks" / stock_name / "figures"
        else:
            self.output_dir = Path(output_dir)
        
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def _series_to_years_and_values(series: pd.Series) -> Tuple[np.ndarray, np.ndarray]:
        """
        将 Series 转为 (年份数组, 数值数组)，按年份升序（左旧右新）。
        支持索引为：报告期(如20231231)、年份(如2023)、或位置(0,1,2,...)。
        """
        idx = np.asarray(series.index)
        vals = np.asarray(series.values)

        # 报告期：如 20231231 -> 2023
        if len(idx) > 0 and np.all(idx >= 19000000) and np.all(idx <= 21000000):
            years = (idx // 1e4).astype(int)
        # 已是年份：1900~2100
        elif len(idx) > 0 and np.all(idx >= 1900) and np.all(idx <= 2100):
            years = idx.astype(int)
        # 位置索引(0,1,2,...)：默认第0行是最近年，反序使左边为更早（无真实年份时 x 为 0,1,2,...）
        else:
            if len(vals) > 1:
                vals = np.flipud(vals)
            years = np.arange(len(idx), dtype=int)
            return years, vals

        # 按年份升序：左边更早，右边更近
        sort_idx = np.argsort(years)
        years = years[sort_idx]
        vals = vals[sort_idx]
        return years, vals

    # 时间序列图字体默认值，便于外部复用或覆盖
    DEFAULT_FONT = {
        'title_fontsize': 16,
        'title_fontfamily': None,
        'xlabel_fontsize': 14,
        'xlabel_fontfamily': None,
        'ylabel_fontsize': 14,
        'ylabel_fontfamily': None,
        'legend_fontsize': 12,
        'legend_fontfamily': None,
        'tick_fontsize': 10,
        'tick_fontfamily': None,
        'right_ylabel_fontsize': 14,
        'right_legend_fontsize': 12,
    }

    def plot_time_series(
        self,
        data_dict: Dict[str, pd.Series],
        title: str,
        ylabel: str,
        filename: Optional[str] = None,
        figsize: Tuple[int, int] = (12, 8),
        show: bool = False,
        right_axis: Optional[Dict[str, pd.Series]] = None,
        right_ylabel: Optional[str] = None,
        years: Optional[Union[np.ndarray, pd.Series, List[int]]] = None,
        font: Optional[Dict[str, Any]] = None,
        unit: str = '元',
    ):
        """
        绘制时间序列图。时间轴按年份升序（左侧更早，右侧更近）。

        Parameters
        ----------
        data_dict : dict
            数据字典，key 为图例标签，value 为 Series。
            Series 的索引可以是：报告期(如 20231231)、年份(如 2023)、或位置(0,1,2,...)。
            报告期会按 报告期//1e4 转为整数年份。
        title : str
            图表标题
        ylabel : str
            Y 轴标签
        filename : str, optional
            保存的文件名（不含扩展名）
        figsize : tuple
            图表大小
        show : bool
            是否显示图表
        right_axis : dict, optional
            右轴数据（格式同 data_dict）
        right_ylabel : str, optional
            右轴 Y 轴标签
        years : array-like, optional
            当 Series 为位置索引(0,1,2,...)时，可传入对应年份序列，与各 Series 按位置一一对应。
        font : dict, optional
            字体、字号等。只传需要覆盖的键，未传的用默认值。
            可选键：title_fontsize, title_fontfamily, xlabel_fontsize, xlabel_fontfamily,
            ylabel_fontsize, ylabel_fontfamily, legend_fontsize, legend_fontfamily,
            tick_fontsize, tick_fontfamily, right_ylabel_fontsize, right_legend_fontsize。
            例如: font=dict(title_fontsize=18, tick_fontsize=11)
        unit : str, optional
            Y 轴单位，原始数据视为“元”。可选：'元'、'百万元'、'亿元'、'百亿元'，默认 '元'。
            传入后会对绘图数据做相应除法换算（如百万元则除以 1e6）。
        """
        divisor = Y_UNIT_DIVISOR.get(unit, 1)
        merged = {**self.DEFAULT_FONT}
        if font:
            merged.update({k: v for k, v in font.items() if v is not None})

        def _font_kw(prefix: str) -> dict:
            kw: Dict[str, Any] = {}
            if merged.get(f'{prefix}_fontsize') is not None:
                kw['fontsize'] = merged[f'{prefix}_fontsize']
            if merged.get(f'{prefix}_fontfamily'):
                kw['fontfamily'] = merged[f'{prefix}_fontfamily']
            return kw

        fig, ax = plt.subplots(figsize=figsize)

        for label, series in data_dict.items():
            if years is not None and len(years) == len(series):
                x = np.asarray(years).astype(int)
                v = np.asarray(series.values)
                if len(v) > 1 and x[0] > x[-1]:
                    x = np.flipud(x)
                    v = np.flipud(v)
            else:
                x, v = self._series_to_years_and_values(series)
            v = v / divisor
            ax.plot(x, v, label=label, marker='o')
            ax.scatter(x, v)

        ax.set_title(title, **_font_kw('title'))
        ax.set_xlabel('年度', **_font_kw('xlabel'))
        ax.set_ylabel(ylabel, **_font_kw('ylabel'))
        leg_kw: Dict[str, Any] = dict(loc='best')
        leg_font = _font_kw('legend')
        if leg_font.get('fontfamily'):
            leg_kw['prop'] = mpl.font_manager.FontProperties(
                family=leg_font['fontfamily'],
                size=leg_font.get('fontsize', merged['legend_fontsize']),
            )
        else:
            leg_kw.update({k: v for k, v in leg_font.items() if k == 'fontsize'})
        ax.legend(**leg_kw)
        ax.grid(True, alpha=0.3)

        if merged.get('tick_fontsize') is not None:
            ax.tick_params(axis='both', labelsize=merged['tick_fontsize'])
        if merged.get('tick_fontfamily') is not None:
            for label_obj in ax.get_xticklabels() + ax.get_yticklabels():
                label_obj.set_fontfamily(merged['tick_fontfamily'])

        if right_axis:
            axr = ax.twinx()
            for label, series in right_axis.items():
                if years is not None and len(years) == len(series):
                    x = np.asarray(years).astype(int)
                    v = np.asarray(series.values)
                    if len(v) > 1 and x[0] > x[-1]:
                        x = np.flipud(x)
                        v = np.flipud(v)
                else:
                    x, v = self._series_to_years_and_values(series)
                v = v / divisor
                axr.plot(x, v, label=label, linestyle='--', marker='*')
            if right_ylabel:
                axr.set_ylabel(right_ylabel, fontsize=merged['right_ylabel_fontsize'])
            axr.legend(loc='upper right', fontsize=merged['right_legend_fontsize'])
            if merged.get('tick_fontsize') is not None:
                axr.tick_params(axis='y', labelsize=merged['tick_fontsize'])
            if merged.get('tick_fontfamily') is not None:
                for label_obj in axr.get_yticklabels():
                    label_obj.set_fontfamily(merged['tick_fontfamily'])

        plt.tight_layout()

        if filename:
            filepath = self.output_dir / f"{filename}.png"
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"图表已保存到: {filepath}")

        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_barh_comparison(
        self,
        data: pd.Series,
        title: str,
        xlabel: str,
        filename: Optional[str] = None,
        figsize: Tuple[int, int] = (12, 8),
        show: bool = False,
        highlight: Optional[str] = None,
        show_mean: bool = True,
        show_median: bool = True
    ):
        """
        绘制横向柱状对比图（用于同行对比）
        
        Parameters
        ----------
        data : pd.Series
            数据序列，index为股票名称，values为指标值
        title : str
            图表标题
        xlabel : str
            X轴标签
        filename : str, optional
            保存的文件名
        figsize : tuple
            图表大小
        show : bool
            是否显示图表
        highlight : str, optional
            要高亮的股票名称
        show_mean : bool
            是否显示平均值线
        show_median : bool
            是否显示中位数线
        """
        fig, ax = plt.subplots(figsize=figsize)
        
        # 排序
        data_sorted = data.sort_values(ascending=True)
        
        # 绘制柱状图
        bars = ax.barh(data_sorted.index, data_sorted.values)
        
        # 高亮目标股票
        if highlight and highlight in data_sorted.index:
            idx = list(data_sorted.index).index(highlight)
            bars[idx].set_color('red')
            bars[idx].set_edgecolor('black')
            bars[idx].set_linewidth(2)
        
        # 添加平均值和中位数线
        if show_mean:
            mean_val = data_sorted.mean()
            ax.axvline(mean_val, color='red', linestyle='--', label=f'平均值: {mean_val:.2f}')
        
        if show_median:
            median_val = data_sorted.median()
            ax.axvline(median_val, color='yellow', linestyle='--', label=f'中位数: {median_val:.2f}')
        
        ax.set_title(title, fontsize=16)
        ax.set_xlabel(xlabel, fontsize=14)
        ax.set_ylabel('股票名称', fontsize=14)
        ax.legend(fontsize=12)
        ax.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        
        if filename:
            filepath = self.output_dir / f"{filename}.png"
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"图表已保存到: {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_multi_series_comparison(
        self,
        data_dict: Dict[str, pd.Series],
        title: str,
        ylabel: str,
        filename: Optional[str] = None,
        figsize: Tuple[int, int] = (12, 8),
        show: bool = False,
        years: Optional[Union[np.ndarray, pd.Series, List[int]]] = None,
    ):
        """
        绘制多条时间序列对比图（用于同行对比）。时间轴按年份升序（左旧右新）。
        
        Parameters
        ----------
        data_dict : dict
            数据字典，key 为图例标签，value 为 Series（索引可为报告期/年份/位置）
        title : str
            图表标题
        ylabel : str
            Y 轴标签
        filename : str, optional
            保存的文件名
        figsize : tuple
            图表大小
        show : bool
            是否显示图表
        years : array-like, optional
            当 Series 为位置索引时，可传入对应年份序列
        """
        fig, ax = plt.subplots(figsize=figsize)

        for label, series in data_dict.items():
            if years is not None and len(years) == len(series):
                x = np.asarray(years).astype(int)
                v = np.asarray(series.values)
                if len(v) > 1 and x[0] > x[-1]:
                    x = np.flipud(x)
                    v = np.flipud(v)
            else:
                x, v = self._series_to_years_and_values(series)
            ax.plot(x, v, label=label, marker='o')

        ax.set_title(title, fontsize=16)
        ax.set_xlabel('年度', fontsize=14)
        ax.set_ylabel(ylabel, fontsize=14)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()

        if filename:
            filepath = self.output_dir / f"{filename}.png"
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"图表已保存到: {filepath}")

        if show:
            plt.show()
        else:
            plt.close()
