"""Deterministic analytics for the personal finance dashboard."""

from datetime import date
from typing import Any, Dict, List, Optional

from backend.finance_models import DiversificationSuggestion, ForecastScenario
from backend.data_manager import DataManager


class FinanceAnalysisEngine:
    """Computes finance dashboard summaries, trends, forecasts, and guidance."""

    def __init__(self, data_manager: DataManager):
        self.data_manager = data_manager

    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Return current totals plus recent trend summaries."""
        snapshot = self.data_manager.get_latest_portfolio_snapshot()
        allocation = self.data_manager.get_latest_allocation_snapshot()
        six_month_trend = self.data_manager.get_trend_data(months=6)

        last_month_delta = 0.0
        if len(six_month_trend["net_worth"]) >= 2:
            last_month_delta = (
                six_month_trend["net_worth"][-1]["value"] -
                six_month_trend["net_worth"][-2]["value"]
            )

        return {
            "current_month": snapshot.month_end_date.isoformat(),
            "totals": {
                "assets": round(snapshot.total_assets, 2),
                "liabilities": round(snapshot.total_liabilities, 2),
                "net_worth": round(snapshot.net_worth, 2),
                "month_over_month_change": round(last_month_delta, 2),
            },
            "allocation": allocation.dict() if allocation else None,
            "counts": self.data_manager.get_finance_counts(),
            "history_months_available": self.data_manager.get_history_months_available(),
        }

    def get_accounts_overview(self) -> Dict[str, Any]:
        """Return grouped account, asset, and liability details."""
        return {
            "institutions": self.data_manager.list_institutions(),
            "accounts": self.data_manager.list_accounts(),
            "manual_assets": self.data_manager.list_manual_assets(),
            "liabilities": self.data_manager.list_liabilities(),
        }

    def get_trends(
        self,
        months: int = 6,
        account_type: Optional[str] = None,
        institution_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Return chart-friendly monthly trend series."""
        return self.data_manager.get_trend_data(
            months=months,
            account_type=account_type,
            institution_id=institution_id,
        )

    def get_forecast(self, months: int = 12) -> Dict[str, ForecastScenario]:
        """Project deterministic net worth scenarios forward month by month."""
        latest = self.data_manager.get_latest_portfolio_snapshot()
        monthly_inflow = 1500.0
        scenarios = {
            "conservative": {"return_rate": 0.003, "asset_growth": 0.001, "debt_paydown": 0.015},
            "baseline": {"return_rate": 0.005, "asset_growth": 0.002, "debt_paydown": 0.02},
            "optimistic": {"return_rate": 0.007, "asset_growth": 0.003, "debt_paydown": 0.025},
        }

        output: Dict[str, ForecastScenario] = {}
        for name, assumptions in scenarios.items():
            current_assets = latest.total_assets
            current_liabilities = latest.total_liabilities
            rows: List[Dict[str, Any]] = []

            for offset in range(1, months + 1):
                current_assets = (current_assets + monthly_inflow) * (1 + assumptions["return_rate"] + assumptions["asset_growth"])
                current_liabilities = max(0.0, current_liabilities * (1 - assumptions["debt_paydown"]))
                rows.append({
                    "month_index": offset,
                    "projected_assets": round(current_assets, 2),
                    "projected_liabilities": round(current_liabilities, 2),
                    "projected_net_worth": round(current_assets - current_liabilities, 2),
                })

            output[name] = ForecastScenario(
                scenario_name=name,
                months=rows,
                assumptions={
                    "monthly_inflow": monthly_inflow,
                    **assumptions,
                },
            )

        return output

    def get_diversification_insights(self) -> List[DiversificationSuggestion]:
        """Produce deterministic diversification suggestions."""
        allocation = self.data_manager.get_latest_allocation_snapshot()
        latest = self.data_manager.get_latest_portfolio_snapshot()
        suggestions: List[DiversificationSuggestion] = []

        if allocation.real_estate_pct > 55:
            suggestions.append(DiversificationSuggestion(
                title="High real estate concentration",
                severity="medium",
                rationale="A large share of assets is tied to real estate. Consider balancing future contributions toward liquid investments.",
                metric=allocation.real_estate_pct,
            ))

        if allocation.cash_pct < 10:
            suggestions.append(DiversificationSuggestion(
                title="Cash buffer looks thin",
                severity="medium",
                rationale="Cash is a small share of total assets. A larger emergency reserve can reduce the need to sell long-term assets.",
                metric=allocation.cash_pct,
            ))

        if latest.total_liabilities and latest.total_assets:
            debt_ratio = latest.total_liabilities / latest.total_assets
            if debt_ratio > 0.35:
                suggestions.append(DiversificationSuggestion(
                    title="Debt load is elevated",
                    severity="high",
                    rationale="Liabilities represent a sizable percentage of assets. Prioritizing high-interest debt payoff could improve flexibility.",
                    metric=round(debt_ratio * 100, 2),
                ))

        if not suggestions:
            suggestions.append(DiversificationSuggestion(
                title="Allocation appears balanced",
                severity="low",
                rationale="Current asset mix does not show any obvious single-source concentration from the available data.",
                metric=None,
            ))

        return suggestions
