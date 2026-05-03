import pandas as pd
from dataclasses import dataclass, field
from typing import List


@dataclass
class FinancialPayload:
    """
    The Single Source of Truth for the valuation pipeline.
    Contains a MultiIndex DataFrame: (ts_code, year) -> Financial Metrics
    """
    ts_codes: List[str]
    data: pd.DataFrame = field(default_factory=pd.DataFrame)
    applied_analyses: List[str] = field(default_factory=list)

    def is_empty(self) -> bool:
        return self.data.empty

    def append_metrics(self, analysis_name: str, new_metrics: pd.DataFrame) -> None:
        """
        Merges newly calculated metrics into the core wide table.
        The new_metrics MUST share the same MultiIndex (ts_code, year).
        """
        self.data = self.data.join(new_metrics, how='left')
        self.applied_analyses.append(analysis_name)
