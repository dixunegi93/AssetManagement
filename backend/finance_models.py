"""Pydantic models for the personal finance dashboard domain."""

from datetime import date, datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


AccountType = Literal[
    "savings",
    "checking",
    "brokerage",
    "retirement",
    "credit_card",
    "loan",
    "manual_real_estate",
    "manual_other_asset",
]
SourceType = Literal["manual", "seed", "import", "aggregator"]
SnapshotFrequency = Literal["monthly", "daily"]


class Institution(BaseModel):
    """Financial institution or source of an account."""

    institution_id: str
    name: str
    type: str


class Account(BaseModel):
    """Tracked financial account."""

    account_id: str
    institution_id: str
    name: str
    account_type: AccountType
    current_value: float = 0.0
    currency: str = "USD"
    is_asset: bool = True
    source_type: SourceType = "manual"
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)


class ManualAsset(BaseModel):
    """User-maintained asset outside of synced institutions."""

    asset_id: str
    name: str
    asset_type: Literal["real_estate", "other"]
    current_value: float
    currency: str = "USD"
    source_type: SourceType = "manual"
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


class Liability(BaseModel):
    """User-tracked liability such as a credit card or mortgage."""

    liability_id: str
    name: str
    liability_type: Literal["credit_card", "mortgage", "personal_loan", "other"]
    current_balance: float
    currency: str = "USD"
    institution_id: Optional[str] = None
    source_type: SourceType = "manual"
    apr: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.now)


class Holding(BaseModel):
    """Investment holding used for future brokerage expansion."""

    holding_id: str
    account_id: str
    symbol: str
    name: str
    asset_class: Literal["cash", "equity", "bond", "fund", "real_estate", "crypto", "other"]
    quantity: float
    price: float
    market_value: float
    as_of_date: date


class BalanceSnapshot(BaseModel):
    """Point-in-time value for an account, asset, or liability."""

    snapshot_id: str
    object_type: Literal["account", "manual_asset", "liability"]
    object_id: str
    month_end_date: date
    value: float
    source_type: SourceType = "manual"
    frequency: SnapshotFrequency = "monthly"
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)


class NetWorthSnapshot(BaseModel):
    """Aggregated net worth snapshot for a month."""

    month_end_date: date
    total_assets: float
    total_liabilities: float
    net_worth: float
    data_points: int


class AllocationSnapshot(BaseModel):
    """Aggregated allocation percentages for a month."""

    month_end_date: date
    cash_pct: float
    investments_pct: float
    real_estate_pct: float
    other_pct: float


class ForecastScenario(BaseModel):
    """Projected deterministic monthly net worth values."""

    scenario_name: Literal["conservative", "baseline", "optimistic"]
    months: List[Dict[str, Any]]
    assumptions: Dict[str, float]


class DiversificationSuggestion(BaseModel):
    """Structured diversification insight."""

    title: str
    severity: Literal["low", "medium", "high"]
    rationale: str
    metric: Optional[float] = None


class CreateAccountRequest(BaseModel):
    """Payload for creating an account."""

    institution_id: str
    name: str
    account_type: AccountType
    currency: str = "USD"
    is_asset: bool = True
    source_type: SourceType = "manual"
    metadata: Dict[str, Any] = Field(default_factory=dict)


class CreateManualAssetRequest(BaseModel):
    """Payload for creating a manual asset."""

    name: str
    asset_type: Literal["real_estate", "other"]
    current_value: float
    currency: str = "USD"
    source_type: SourceType = "manual"
    notes: Optional[str] = None


class CreateLiabilityRequest(BaseModel):
    """Payload for creating a liability."""

    name: str
    liability_type: Literal["credit_card", "mortgage", "personal_loan", "other"]
    current_balance: float
    currency: str = "USD"
    institution_id: Optional[str] = None
    source_type: SourceType = "manual"
    apr: Optional[float] = None


class ManualSnapshotRequest(BaseModel):
    """Payload for adding or updating a monthly manual snapshot."""

    object_type: Literal["account", "manual_asset", "liability"]
    object_id: str
    month_end_date: date
    value: float
    source_type: SourceType = "manual"
    frequency: SnapshotFrequency = "monthly"
    metadata: Dict[str, Any] = Field(default_factory=dict)
