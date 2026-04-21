# AssetManagement

A modern, API-driven personal finance and asset management system. Track accounts, investments, real estate, and liabilities across multiple institutions with time-series balance snapshots for trend analysis and forecasting.

## Features

### 📊 **Multi-Asset Portfolio Tracking**
- **Accounts**: Track bank accounts, savings, and brokerage accounts across institutions
- **Manual Assets**: Record real estate, vehicles, and other physical assets with manual valuations
- **Liabilities**: Track credit cards, loans, and other debts
- **Time-Series Snapshots**: Capture monthly snapshots of all account and asset balances for historical analysis

### 💼 **Financial Institutions**
- Support for multiple institution types: banks, brokerages, credit card providers
- Flexible account type classification (checking, savings, brokerage, etc.)
- Metadata support for custom categorization and subcategories

### 📈 **Financial Analysis & Insights**
- **Dashboard Summary**: High-level portfolio overview with asset allocation
- **Trend Analysis**: Month-on-month trend visualization for accounts, institutions, and asset types
- **Forecasting**: Deterministic scenario-based forecasts for future portfolio values
- **Diversification Guidance**: Data-driven suggestions for portfolio rebalancing

### 🎨 **Web Dashboard**
- Built-in HTML5 dashboard for portfolio visualization
- Real-time account overview and asset allocation charts
- No external dependencies required (uses Chart.js)


## Quick Start

### Prerequisites
- Python 3.10+
- pip or conda

### Installation

```bash
# Clone repository
cd AssetManagement

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Server

```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Server will start at `http://localhost:8000`

### Accessing the Dashboard

Open your browser to: `http://localhost:8000/finance`

## API Endpoints

### Finance Dashboard
- `GET /finance` - Serve the built-in finance dashboard

### Accounts & Institutions
- `GET /accounts` - Get all accounts, institutions, assets, and liabilities
- `POST /accounts` - Create a new manual account
- `GET /institutions` - List all finance institutions

### Assets & Liabilities
- `POST /manual-assets` - Create a manual asset (e.g., real estate)
- `POST /liabilities` - Create a liability (e.g., credit card)

### Snapshots & History
- `POST /snapshots/manual` - Create or update a monthly balance snapshot
- `GET /trends` - Get month-on-month trend data (configurable months and filters)
- `GET /forecast` - Get deterministic 12-month forecast scenarios
- `GET /advisor/diversification` - Get diversification and rebalancing suggestions

### Health
- `GET /health` - Service health check

## Data Structure

### Accounts
```json
{
  "account_id": "acct_checking",
  "institution_id": "inst_bank",
  "name": "Primary Checking",
  "account_type": "bank",
  "is_asset": true,
  "source_type": "seed|manual|api",
  "metadata": {}
}
```

### Manual Assets
```json
{
  "asset_id": "asset_home",
  "name": "Primary Residence",
  "asset_type": "real_estate",
  "current_value": 485000,
  "source_type": "manual",
  "notes": "Manual valuation"
}
```

### Liabilities
```json
{
  "liability_id": "liab_credit_card",
  "name": "Rewards Credit Card",
  "liability_type": "credit_card",
  "current_balance": 4100,
  "apr": 21.99
}
```

### Balance Snapshots
```json
{
  "snapshot_id": "snap_acct_checking_2024-12-31",
  "object_type": "account|manual_asset|liability",
  "object_id": "acct_checking",
  "month_end_date": "2024-12-31",
  "value": 11800,
  "source_type": "seed|manual|api",
  "metadata": {}
}
```

## Project Structure

```
AssetManagement/
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── data_manager.py         # Finance data persistence
│   ├── finance_analysis.py     # Financial analysis engine
│   ├── finance_models.py       # Pydantic models for finance data
│   ├── models.py               # Generic models (chat, cache, websocket)
│   ├── __init__.py             # Package initialization
│   └── requirements.txt        # Python dependencies
├── frontend/
│   └── finance_dashboard.html  # Interactive web dashboard
├── data/
│   └── finance/                # Finance data persistence directory
│       ├── accounts.json
│       ├── institutions.json
│       ├── manual_assets.json
│       ├── liabilities.json
│       └── snapshots.json
├── requirements.txt            # Project dependencies
└── README.md                   # This file
```

## Configuration

### Data Directory
By default, finance data is stored in `./data/finance/`. This can be customized when initializing `DataManager`:

```python
from backend.data_manager import DataManager
dm = DataManager(data_dir="custom_data_path")
```

## Roadmap

### Phase 2: API Integrations
- [ ] Real Plaid API integration for automatic account sync
- [ ] Stock/crypto pricing APIs for automated portfolio valuation
- [ ] Real estate property value APIs

### Phase 3: Enhanced Analytics
- [ ] Machine learning-based spending categorization
- [ ] Tax optimization recommendations
- [ ] Automated rebalancing alerts

### Phase 4: Collaboration & Sharing
- [ ] Multi-user accounts and permissions
- [ ] Family/joint account management
- [ ] Portfolio sharing and advisory features

## Contributing

Contributions welcome! Please ensure:
1. Code follows existing patterns
2. All models use Pydantic for validation
3. API endpoints are well-documented
4. Changes maintain backward compatibility where possible

## License

MIT License - See LICENSE file for details

## Support

For issues, feature requests, or questions:
- Open an issue on GitHub
- Contact the development team

---

**Last Updated**: April 2026  
**Version**: 1.0.0

