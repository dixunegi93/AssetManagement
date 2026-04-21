"""FastAPI backend for personal finance management and asset tracking."""

import logging
from typing import Optional, Dict, Any
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.finance_analysis import FinanceAnalysisEngine
from backend.finance_models import (
    CreateAccountRequest,
    CreateLiabilityRequest,
    CreateManualAssetRequest,
    ManualSnapshotRequest,
)
from backend.data_manager import DataManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Global instances
data_manager: Optional[DataManager] = None
finance_analysis: Optional[FinanceAnalysisEngine] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown"""
    global data_manager, finance_analysis
    
    # Startup
    logger.info("Starting AssetManagement...")
    data_manager = DataManager("data")
    finance_analysis = FinanceAnalysisEngine(data_manager)
    logger.info("AssetManagement started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AssetManagement...")
    # Cleanup if needed


# Create FastAPI app
app = FastAPI(
    title="AssetManagement",
    description="Personal Finance and Asset Management API",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
FINANCE_DASHBOARD_FILE = FRONTEND_DIR / "finance_dashboard.html"

# Mount static files from frontend directory
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


# ==================== Finance Dashboard Endpoints ====================

@app.get("/finance")
async def finance_dashboard():
    """Serve the built-in finance MVP dashboard."""
    if not FINANCE_DASHBOARD_FILE.exists():
        raise HTTPException(status_code=404, detail="Finance dashboard file not found")
    return FileResponse(FINANCE_DASHBOARD_FILE)


@app.get("/dashboard/summary")
async def get_dashboard_summary():
    """Return finance dashboard summary cards and allocation."""
    if not finance_analysis:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    return finance_analysis.get_dashboard_summary()


@app.get("/accounts")
async def get_accounts():
    """Return accounts, institutions, assets, and liabilities."""
    if not finance_analysis:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    return finance_analysis.get_accounts_overview()


@app.post("/accounts")
async def create_account(request: CreateAccountRequest):
    """Create a manual account."""
    if not data_manager:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    account = data_manager.create_account(request.dict())
    return {"account": account}


@app.get("/institutions")
async def get_institutions():
    """List finance institutions."""
    if not data_manager:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    return {"institutions": data_manager.list_institutions()}


@app.post("/manual-assets")
async def create_manual_asset(request: CreateManualAssetRequest):
    """Create a manual asset and snapshot."""
    if not data_manager:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    asset = data_manager.create_manual_asset(request.dict())
    return {"manual_asset": asset}


@app.post("/liabilities")
async def create_liability(request: CreateLiabilityRequest):
    """Create a manual liability and snapshot."""
    if not data_manager:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    liability = data_manager.create_liability(request.dict())
    return {"liability": liability}


@app.post("/snapshots/manual")
async def create_manual_snapshot(request: ManualSnapshotRequest):
    """Create or update a monthly snapshot."""
    if not data_manager:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    snapshot = data_manager.upsert_manual_snapshot(request.dict())
    return {"snapshot": snapshot}


@app.get("/trends")
async def get_trends(
    months: int = 6,
    account_type: Optional[str] = None,
    institution_id: Optional[str] = None,
):
    """Return month-on-month finance trend data."""
    if not finance_analysis:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    return finance_analysis.get_trends(
        months=months,
        account_type=account_type,
        institution_id=institution_id,
    )


@app.get("/forecast")
async def get_forecast(months: int = 12):
    """Return deterministic forecast scenarios."""
    if not finance_analysis:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    return finance_analysis.get_forecast(months=months)


@app.get("/advisor/diversification")
async def get_diversification_insights():
    """Return deterministic diversification guidance."""
    if not finance_analysis:
        raise HTTPException(status_code=503, detail="Finance service not initialized")
    return {"suggestions": finance_analysis.get_diversification_insights()}


# ==================== Utility Endpoints ====================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "data_manager": data_manager is not None,
            "finance_analysis": finance_analysis is not None,
        }
    }


# ==================== Main Entry Point ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
