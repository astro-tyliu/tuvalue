from typing import Callable, Dict, Any
from .payload import FinancialPayload


class ComponentRegistry:
    """Manages the execution of analyzer and visualizer plugins."""

    def __init__(self):
        self._analyzers: Dict[str, Callable] = {}
        self._charts: Dict[str, Callable] = {}

    def register_analyzer(self, name: str, func: Callable) -> None:
        self._analyzers[name] = func

    def register_chart(self, name: str, func: Callable) -> None:
        self._charts[name] = func

    def run_analysis(self, payload: FinancialPayload, name: str, **kwargs) -> None:
        if name not in self._analyzers:
            raise ValueError(f"Analyzer '{name}' not registered.")

        result_df = self._analyzers[name](payload.data, **kwargs)
        payload.append_metrics(name, result_df)

    def draw_chart(self, payload: FinancialPayload, name: str, **kwargs) -> Any:
        if name not in self._charts:
            raise ValueError(f"Chart '{name}' not registered.")

        return self._charts[name](payload.data, **kwargs)
