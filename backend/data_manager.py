"""Data manager for personal finance persistence."""

import json
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Type
from uuid import uuid4

from pydantic import BaseModel

from backend.finance_models import (
    Account,
    BalanceSnapshot,
    Institution,
    Liability,
    ManualAsset,
)


class DataManager:
    """Manages finance records and time-series history."""

    HISTORY_RETENTION_MONTHS = 36

    def __init__(self, data_dir: str = "data"):
        """Initialize DataManager with data directory"""
        self.data_dir = Path(data_dir)
        self.finance_dir = self.data_dir / "finance"

        # Create directories if they don't exist
        self.finance_dir.mkdir(parents=True, exist_ok=True)

        self.institutions_file = self.finance_dir / "institutions.json"
        self.accounts_file = self.finance_dir / "accounts.json"
        self.manual_assets_file = self.finance_dir / "manual_assets.json"
        self.liabilities_file = self.finance_dir / "liabilities.json"
        self.snapshots_file = self.finance_dir / "snapshots.json"

        self._ensure_finance_seed_data()

    def _json_default(self, value: Any) -> Any:
        """Serialize values that are not JSON-native."""
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        if isinstance(value, BaseModel):
            return value.dict()
        raise TypeError(f"Unsupported type for serialization: {type(value)}")

    def _load_records(self, path: Path, model_cls: Type[BaseModel]) -> List[Any]:
        """Load a JSON list of model records from disk."""
        if not path.exists():
            return []

        with open(path, "r") as handle:
            raw = json.load(handle)

        return [model_cls(**item) for item in raw]

    def _save_records(self, path: Path, records: List[BaseModel]):
        """Save model records as JSON."""
        with open(path, "w") as handle:
            json.dump([record.dict() for record in records], handle, indent=2, default=self._json_default)

    def _month_end(self, base_date: date) -> date:
        """Return the calendar month-end for the provided date."""
        next_month = base_date.replace(day=28) + timedelta(days=4)
        return next_month - timedelta(days=next_month.day)

    def _month_end_months_ago(self, months_ago: int) -> date:
        """Return a month-end date N months before today."""
        today = date.today()
        year = today.year
        month = today.month - months_ago
        while month <= 0:
            month += 12
            year -= 1
        return self._month_end(date(year, month, 1))

    def _ensure_finance_seed_data(self):
        """Create seed finance data with six months of history for the MVP."""
        if all(path.exists() for path in [
            self.institutions_file,
            self.accounts_file,
            self.manual_assets_file,
            self.liabilities_file,
            self.snapshots_file,
        ]):
            return

        institutions = [
            Institution(institution_id="inst_bank", name="Everyday Bank", type="bank"),
            Institution(institution_id="inst_broker", name="North Star Brokerage", type="brokerage"),
            Institution(institution_id="inst_card", name="Summit Card", type="credit_card"),
        ]
        accounts = [
            Account(
                account_id="acct_checking",
                institution_id="inst_bank",
                name="Primary Checking",
                account_type="checking",
                is_asset=True,
                source_type="seed",
                metadata={"subcategory": "checking"},
            ),
            Account(
                account_id="acct_savings",
                institution_id="inst_bank",
                name="High Yield Savings",
                account_type="savings",
                is_asset=True,
                source_type="seed",
                metadata={"subcategory": "savings"},
            ),
            Account(
                account_id="acct_brokerage",
                institution_id="inst_broker",
                name="Long-Term Brokerage",
                account_type="brokerage",
                is_asset=True,
                source_type="seed",
            ),
        ]
        manual_assets = [
            ManualAsset(
                asset_id="asset_home",
                name="Primary Residence",
                asset_type="real_estate",
                current_value=485000,
                source_type="seed",
                notes="Manual valuation for MVP sample data",
            )
        ]
        liabilities = [
            Liability(
                liability_id="liab_credit_card",
                name="Rewards Credit Card",
                liability_type="credit_card",
                current_balance=4100,
                institution_id="inst_card",
                source_type="seed",
                apr=21.99,
            )
        ]

        seed_series = {
            "acct_checking": [9200, 9800, 10150, 10850, 11320, 11800],
            "acct_savings": [14800, 15250, 15720, 16100, 16650, 17100],
            "acct_brokerage": [70500, 72400, 75150, 76850, 79200, 81500],
            "asset_home": [460000, 464000, 468000, 474000, 479000, 485000],
            "liab_credit_card": [6200, 5800, 5400, 5050, 4525, 4100],
        }

        snapshots: List[BalanceSnapshot] = []
        month_ends = [self._month_end_months_ago(months_ago) for months_ago in range(5, -1, -1)]
        for index, month_end in enumerate(month_ends):
            snapshots.extend([
                BalanceSnapshot(
                    snapshot_id=f"snap_acct_checking_{month_end.isoformat()}",
                    object_type="account",
                    object_id="acct_checking",
                    month_end_date=month_end,
                    value=seed_series["acct_checking"][index],
                    source_type="seed",
                    metadata={"label": "checking"},
                ),
                BalanceSnapshot(
                    snapshot_id=f"snap_acct_savings_{month_end.isoformat()}",
                    object_type="account",
                    object_id="acct_savings",
                    month_end_date=month_end,
                    value=seed_series["acct_savings"][index],
                    source_type="seed",
                    metadata={"label": "savings"},
                ),
                BalanceSnapshot(
                    snapshot_id=f"snap_acct_brokerage_{month_end.isoformat()}",
                    object_type="account",
                    object_id="acct_brokerage",
                    month_end_date=month_end,
                    value=seed_series["acct_brokerage"][index],
                    source_type="seed",
                    metadata={"label": "brokerage"},
                ),
                BalanceSnapshot(
                    snapshot_id=f"snap_asset_home_{month_end.isoformat()}",
                    object_type="manual_asset",
                    object_id="asset_home",
                    month_end_date=month_end,
                    value=seed_series["asset_home"][index],
                    source_type="seed",
                    metadata={"label": "residence"},
                ),
                BalanceSnapshot(
                    snapshot_id=f"snap_liab_credit_card_{month_end.isoformat()}",
                    object_type="liability",
                    object_id="liab_credit_card",
                    month_end_date=month_end,
                    value=seed_series["liab_credit_card"][index],
                    source_type="seed",
                    metadata={"label": "credit card"},
                ),
            ])

        self._save_records(self.institutions_file, institutions)
        self._save_records(self.accounts_file, accounts)
        self._save_records(self.manual_assets_file, manual_assets)
        self._save_records(self.liabilities_file, liabilities)
        self._save_records(self.snapshots_file, snapshots)

    def list_institutions(self) -> List[Institution]:
        """Return all institutions."""
        return sorted(
            self._load_records(self.institutions_file, Institution),
            key=lambda institution: institution.name.lower(),
        )

    def list_accounts(self) -> List[Account]:
        """Return all accounts."""
        return sorted(
            self._load_records(self.accounts_file, Account),
            key=lambda account: (account.account_type, account.name.lower()),
        )

    def list_manual_assets(self) -> List[ManualAsset]:
        """Return all user-maintained assets."""
        return sorted(
            self._load_records(self.manual_assets_file, ManualAsset),
            key=lambda asset: asset.name.lower(),
        )

    def list_liabilities(self) -> List[Liability]:
        """Return all liabilities."""
        return sorted(
            self._load_records(self.liabilities_file, Liability),
            key=lambda liability: liability.name.lower(),
        )

    def list_snapshots(self) -> List[BalanceSnapshot]:
        """Return all stored snapshots."""
        return sorted(
            self._load_records(self.snapshots_file, BalanceSnapshot),
            key=lambda snapshot: (snapshot.month_end_date, snapshot.object_type, snapshot.object_id),
        )

    def create_account(self, payload: Dict[str, Any]) -> Account:
        """Create a new account and persist it."""
        accounts = self.list_accounts()
        account = Account(account_id=f"acct_{uuid4().hex[:10]}", **payload)
        accounts.append(account)
        self._save_records(self.accounts_file, accounts)
        return account

    def create_manual_asset(self, payload: Dict[str, Any]) -> ManualAsset:
        """Create a manual asset and store a current-month snapshot."""
        assets = self.list_manual_assets()
        asset = ManualAsset(asset_id=f"asset_{uuid4().hex[:10]}", **payload)
        assets.append(asset)
        self._save_records(self.manual_assets_file, assets)
        self.upsert_manual_snapshot({
            "object_type": "manual_asset",
            "object_id": asset.asset_id,
            "month_end_date": self._month_end(date.today()),
            "value": asset.current_value,
            "source_type": asset.source_type,
            "metadata": {"created_with_asset": True},
        })
        return asset

    def create_liability(self, payload: Dict[str, Any]) -> Liability:
        """Create a liability and store a current-month snapshot."""
        liabilities = self.list_liabilities()
        liability = Liability(liability_id=f"liab_{uuid4().hex[:10]}", **payload)
        liabilities.append(liability)
        self._save_records(self.liabilities_file, liabilities)
        self.upsert_manual_snapshot({
            "object_type": "liability",
            "object_id": liability.liability_id,
            "month_end_date": self._month_end(date.today()),
            "value": liability.current_balance,
            "source_type": liability.source_type,
            "metadata": {"created_with_liability": True},
        })
        return liability

    def upsert_manual_snapshot(self, payload: Dict[str, Any]) -> BalanceSnapshot:
        """Create or replace a monthly snapshot entry."""
        snapshots = self.list_snapshots()
        target_month = payload["month_end_date"]
        if isinstance(target_month, str):
            target_month = date.fromisoformat(target_month)
        target_month = self._month_end(target_month)

        for index, snapshot in enumerate(snapshots):
            if (
                snapshot.object_type == payload["object_type"] and
                snapshot.object_id == payload["object_id"] and
                snapshot.month_end_date == target_month
            ):
                snapshots[index] = BalanceSnapshot(
                    snapshot_id=snapshot.snapshot_id,
                    object_type=payload["object_type"],
                    object_id=payload["object_id"],
                    month_end_date=target_month,
                    value=payload["value"],
                    source_type=payload.get("source_type", snapshot.source_type),
                    frequency=payload.get("frequency", snapshot.frequency),
                    metadata=payload.get("metadata", snapshot.metadata),
                    created_at=snapshot.created_at,
                )
                self._save_records(self.snapshots_file, snapshots)
                return snapshots[index]

        new_snapshot = BalanceSnapshot(
            snapshot_id=f"snap_{uuid4().hex[:12]}",
            object_type=payload["object_type"],
            object_id=payload["object_id"],
            month_end_date=target_month,
            value=payload["value"],
            source_type=payload.get("source_type", "manual"),
            frequency=payload.get("frequency", "monthly"),
            metadata=payload.get("metadata", {}),
        )
        snapshots.append(new_snapshot)
        self._save_records(self.snapshots_file, snapshots)
        return new_snapshot

    def get_finance_counts(self) -> Dict[str, int]:
        """Return basic object counts for the dashboard."""
        return {
            "institutions": len(self.list_institutions()),
            "accounts": len(self.list_accounts()),
            "manual_assets": len(self.list_manual_assets()),
            "liabilities": len(self.list_liabilities()),
            "snapshots": len(self.list_snapshots()),
        }

    def get_history_months_available(self) -> int:
        """Return the number of unique monthly periods available."""
        months = {snapshot.month_end_date for snapshot in self.list_snapshots()}
        return len(months)

    def _build_account_index(self) -> Dict[str, Account]:
        """Return accounts keyed by id."""
        return {account.account_id: account for account in self.list_accounts()}

    def _build_manual_asset_index(self) -> Dict[str, ManualAsset]:
        """Return manual assets keyed by id."""
        return {asset.asset_id: asset for asset in self.list_manual_assets()}

    def _build_liability_index(self) -> Dict[str, Liability]:
        """Return liabilities keyed by id."""
        return {liability.liability_id: liability for liability in self.list_liabilities()}

    def _snapshot_matches_filters(
        self,
        snapshot: BalanceSnapshot,
        accounts: Dict[str, Account],
        account_type: Optional[str],
        institution_id: Optional[str],
    ) -> bool:
        """Return whether a snapshot should be included for the requested filter."""
        if snapshot.object_type == "account":
            account = accounts.get(snapshot.object_id)
            if not account:
                return False
            if account_type and account.account_type != account_type:
                return False
            if institution_id and account.institution_id != institution_id:
                return False
            return True

        if snapshot.object_type == "manual_asset":
            if account_type and account_type not in {"manual_real_estate", "manual_other_asset"}:
                return False
            return True

        if snapshot.object_type == "liability":
            if account_type and account_type not in {"credit_card", "loan"}:
                return False
            if institution_id:
                liability = self._build_liability_index().get(snapshot.object_id)
                if not liability or liability.institution_id != institution_id:
                    return False
            return True

        return True

    def get_portfolio_snapshots(
        self,
        months: int = 6,
        account_type: Optional[str] = None,
        institution_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Aggregate assets, liabilities, and net worth by month."""
        accounts = self._build_account_index()
        snapshots = [
            snapshot for snapshot in self.list_snapshots()
            if self._snapshot_matches_filters(snapshot, accounts, account_type, institution_id)
        ]
        unique_months = sorted({snapshot.month_end_date for snapshot in snapshots})
        if months:
            unique_months = unique_months[-months:]

        monthly_values: List[Dict[str, Any]] = []
        for month_end in unique_months:
            total_assets = 0.0
            total_liabilities = 0.0
            points = 0
            for snapshot in snapshots:
                if snapshot.month_end_date != month_end:
                    continue
                points += 1
                if snapshot.object_type == "liability":
                    total_liabilities += snapshot.value
                else:
                    total_assets += snapshot.value

            monthly_values.append({
                "month_end_date": month_end,
                "total_assets": round(total_assets, 2),
                "total_liabilities": round(total_liabilities, 2),
                "net_worth": round(total_assets - total_liabilities, 2),
                "data_points": points,
            })

        return monthly_values

    def get_latest_portfolio_snapshot(
        self,
        account_type: Optional[str] = None,
        institution_id: Optional[str] = None,
    ) -> Any:
        """Return the most recent aggregate portfolio snapshot as a model-like object."""
        monthly = self.get_portfolio_snapshots(
            months=1,
            account_type=account_type,
            institution_id=institution_id,
        )
        if not monthly:
            raise ValueError("No finance snapshot data available")
        latest = monthly[-1]
        from backend.finance_models import NetWorthSnapshot

        return NetWorthSnapshot(**latest)

    def get_latest_allocation_snapshot(self) -> Any:
        """Return the latest asset allocation percentages."""
        latest_month = self.get_latest_portfolio_snapshot().month_end_date
        accounts = self._build_account_index()
        manual_assets = self._build_manual_asset_index()

        cash = 0.0
        investments = 0.0
        real_estate = 0.0
        other = 0.0

        for snapshot in self.list_snapshots():
            if snapshot.month_end_date != latest_month or snapshot.object_type == "liability":
                continue
            if snapshot.object_type == "account":
                account = accounts.get(snapshot.object_id)
                if not account:
                    continue
                if account.account_type in ("checking", "savings"):
                    cash += snapshot.value
                elif account.account_type in ("brokerage", "retirement"):
                    investments += snapshot.value
                else:
                    other += snapshot.value
            elif snapshot.object_type == "manual_asset":
                asset = manual_assets.get(snapshot.object_id)
                if asset and asset.asset_type == "real_estate":
                    real_estate += snapshot.value
                else:
                    other += snapshot.value

        total = cash + investments + real_estate + other
        from backend.finance_models import AllocationSnapshot

        if total == 0:
            return AllocationSnapshot(
                month_end_date=latest_month,
                cash_pct=0,
                investments_pct=0,
                real_estate_pct=0,
                other_pct=0,
            )

        return AllocationSnapshot(
            month_end_date=latest_month,
            cash_pct=round((cash / total) * 100, 2),
            investments_pct=round((investments / total) * 100, 2),
            real_estate_pct=round((real_estate / total) * 100, 2),
            other_pct=round((other / total) * 100, 2),
        )

    def get_trend_data(
        self,
        months: int = 6,
        account_type: Optional[str] = None,
        institution_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Return chart-ready series for finance dashboard trends."""
        monthly = self.get_portfolio_snapshots(
            months=months,
            account_type=account_type,
            institution_id=institution_id,
        )

        allocation_latest = self.get_latest_allocation_snapshot()
        point_sources: Dict[str, str] = {}
        for snapshot in self.list_snapshots():
            point_sources[snapshot.month_end_date.isoformat()] = snapshot.source_type

        return {
            "months_requested": min(months, self.get_history_months_available()),
            "history_months_available": self.get_history_months_available(),
            "retention_target_months": self.HISTORY_RETENTION_MONTHS,
            "net_worth": [
                {
                    "month": row["month_end_date"].isoformat(),
                    "value": row["net_worth"],
                    "source_type": point_sources.get(row["month_end_date"].isoformat(), "manual"),
                }
                for row in monthly
            ],
            "assets": [
                {
                    "month": row["month_end_date"].isoformat(),
                    "value": row["total_assets"],
                    "source_type": point_sources.get(row["month_end_date"].isoformat(), "manual"),
                }
                for row in monthly
            ],
            "liabilities": [
                {
                    "month": row["month_end_date"].isoformat(),
                    "value": row["total_liabilities"],
                    "source_type": point_sources.get(row["month_end_date"].isoformat(), "manual"),
                }
                for row in monthly
            ],
            "latest_allocation": allocation_latest.dict(),
        }
