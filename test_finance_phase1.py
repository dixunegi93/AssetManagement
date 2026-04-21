"""Smoke tests for the personal finance dashboard MVP."""

from datetime import date
from tempfile import TemporaryDirectory

from backend.data_manager import DataManager
from backend.finance_analysis import FinanceAnalysisEngine


def test_seeded_finance_data():
    """Ensure seed data includes six months of history and core object types."""
    with TemporaryDirectory() as tmpdir:
        manager = DataManager(tmpdir)
        analysis = FinanceAnalysisEngine(manager)

        summary = analysis.get_dashboard_summary()
        trends = analysis.get_trends(months=6)

        assert summary["history_months_available"] >= 6
        assert len(trends["net_worth"]) == 6
        assert len(manager.list_accounts()) >= 3
        assert len(manager.list_manual_assets()) >= 1
        assert len(manager.list_liabilities()) >= 1


def test_manual_snapshot_upsert():
    """Manual snapshot writes should replace the same object/month entry."""
    with TemporaryDirectory() as tmpdir:
        manager = DataManager(tmpdir)
        account_id = manager.list_accounts()[0].account_id
        month_end = date.today().replace(day=1)

        created = manager.upsert_manual_snapshot({
            "object_type": "account",
            "object_id": account_id,
            "month_end_date": month_end,
            "value": 22222,
            "source_type": "manual",
        })
        updated = manager.upsert_manual_snapshot({
            "object_type": "account",
            "object_id": account_id,
            "month_end_date": month_end,
            "value": 33333,
            "source_type": "manual",
        })

        assert created.snapshot_id == updated.snapshot_id
        latest = manager.get_latest_portfolio_snapshot()
        assert latest.total_assets > 0


if __name__ == "__main__":
    test_seeded_finance_data()
    test_manual_snapshot_upsert()
    print("finance phase 1 smoke tests passed")
