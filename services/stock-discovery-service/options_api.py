"""
Options Discovery API Server
Provides options chain, search, and analysis endpoints
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add database path
sys.path.insert(0, str(Path(__file__).parent / "database"))
from database.options_db_helper import (
    get_option_chain,
    search_options,
    get_atm_options,
    get_active_expiries,
    add_expiry,
    get_nearest_expiry,
    update_option_chain_metadata,
    calculate_and_update_pcr,
    save_strategy,
    get_strategies,
    get_high_oi_strikes,
    calculate_max_pain,
    insert_option_contract
)

app = FastAPI(title="Options Discovery API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Request/Response Models ====================

class OptionChainRequest(BaseModel):
    underlying: str
    expiry_date: str

class OptionSearchRequest(BaseModel):
    underlying: Optional[str] = None
    expiry_date: Optional[str] = None
    option_type: Optional[str] = None  # CE or PE
    strike_min: Optional[float] = None
    strike_max: Optional[float] = None
    limit: int = 50

class ATMOptionsRequest(BaseModel):
    underlying: str
    expiry_date: str
    underlying_price: float

class ExpiryRequest(BaseModel):
    underlying: str
    expiry_type: Optional[str] = None  # weekly, monthly, quarterly

class StrategyRequest(BaseModel):
    name: str
    strategy_type: str
    underlying: str
    expiry_date: str
    entry_time: str = "09:30"
    exit_time: str = "15:15"
    max_loss: float = 0.0
    target_profit: float = 0.0
    legs: List[Dict]

class OptionContractRequest(BaseModel):
    symbol: str
    underlying: str
    option_type: str
    strike_price: float
    expiry_date: str
    exchange: str = "NSE"
    lot_size: int = 1
    last_price: float = 0.0
    bid_price: float = 0.0
    ask_price: float = 0.0
    bid_qty: int = 0
    ask_qty: int = 0
    volume: int = 0
    open_interest: int = 0
    delta: float = 0.0
    gamma: float = 0.0
    theta: float = 0.0
    vega: float = 0.0
    rho: float = 0.0
    iv: float = 0.0

# ==================== Health & Status ====================

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "options-api"}

@app.get("/status")
async def status():
    return {
        "initialized": True,
        "service": "options-discovery",
        "endpoints": [
            "/options/chain",
            "/options/search",
            "/options/atm",
            "/options/expiries",
            "/options/pcr",
            "/options/max-pain",
            "/options/high-oi",
            "/strategies/save",
            "/strategies/list"
        ]
    }

# ==================== Option Chain Endpoints ====================

@app.post("/options/chain")
async def get_chain(request: OptionChainRequest):
    """Get complete option chain for an underlying and expiry"""
    try:
        chain = get_option_chain(request.underlying, request.expiry_date)

        if not chain['calls'] and not chain['puts']:
            raise HTTPException(status_code=404, message=f"No option chain found for {request.underlying} {request.expiry_date}")

        return {
            "success": True,
            "data": chain
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/options/search")
async def search(request: OptionSearchRequest):
    """Search options with filters"""
    try:
        results = search_options(
            underlying=request.underlying,
            expiry_date=request.expiry_date,
            option_type=request.option_type,
            strike_min=request.strike_min,
            strike_max=request.strike_max,
            limit=request.limit
        )

        return {
            "success": True,
            "total": len(results),
            "data": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/options/atm")
async def get_atm(request: ATMOptionsRequest):
    """Get ATM call and put options"""
    try:
        atm_options = get_atm_options(
            request.underlying,
            request.expiry_date,
            request.underlying_price
        )

        return {
            "success": True,
            "data": atm_options
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/options/add")
async def add_option(request: OptionContractRequest):
    """Add or update an option contract"""
    try:
        success = insert_option_contract(request.dict())

        if not success:
            raise HTTPException(status_code=500, detail="Failed to insert option contract")

        return {
            "success": True,
            "message": f"Option {request.symbol} added successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== Expiry Endpoints ====================

@app.post("/options/expiries")
async def get_expiries(request: ExpiryRequest):
    """Get active expiry dates"""
    try:
        expiries = get_active_expiries(request.underlying)

        # Filter by expiry type if specified
        if request.expiry_type:
            expiries = [e for e in expiries if e['expiry_type'] == request.expiry_type]

        return {
            "success": True,
            "total": len(expiries),
            "data": expiries
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/options/expiries/nearest/{underlying}")
async def get_nearest(underlying: str, expiry_type: Optional[str] = None):
    """Get nearest expiry for an underlying"""
    try:
        nearest = get_nearest_expiry(underlying, expiry_type)

        if not nearest:
            raise HTTPException(status_code=404, detail=f"No active expiry found for {underlying}")

        return {
            "success": True,
            "expiry_date": nearest
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== Analysis Endpoints ====================

@app.post("/options/pcr")
async def get_pcr(request: OptionChainRequest):
    """Calculate Put-Call Ratio for an option chain"""
    try:
        pcr_data = calculate_and_update_pcr(request.underlying, request.expiry_date)

        return {
            "success": True,
            "data": pcr_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/options/max-pain")
async def get_max_pain(request: OptionChainRequest):
    """Calculate max pain strike"""
    try:
        max_pain = calculate_max_pain(request.underlying, request.expiry_date)

        if max_pain is None:
            raise HTTPException(status_code=404, detail="Could not calculate max pain (no OI data)")

        return {
            "success": True,
            "max_pain_strike": max_pain
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/options/high-oi")
async def get_high_oi(request: OptionChainRequest):
    """Get strikes with highest open interest"""
    try:
        high_oi = get_high_oi_strikes(request.underlying, request.expiry_date, limit=10)

        return {
            "success": True,
            "data": high_oi
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== Strategy Endpoints ====================

@app.post("/strategies/save")
async def create_strategy(request: StrategyRequest):
    """Save an option strategy"""
    try:
        strategy_id = save_strategy(request.dict())

        if strategy_id < 0:
            raise HTTPException(status_code=500, detail="Failed to save strategy")

        return {
            "success": True,
            "strategy_id": strategy_id,
            "message": f"Strategy '{request.name}' saved successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/strategies/list")
async def list_strategies(underlying: Optional[str] = None, strategy_type: Optional[str] = None):
    """Get saved strategies"""
    try:
        strategies = get_strategies(underlying, strategy_type)

        return {
            "success": True,
            "total": len(strategies),
            "data": strategies
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== Bulk Operations ====================

@app.post("/options/bulk-add")
async def bulk_add_options(contracts: List[OptionContractRequest]):
    """Bulk add option contracts"""
    try:
        success_count = 0
        failed = []

        for contract in contracts:
            if insert_option_contract(contract.dict()):
                success_count += 1
            else:
                failed.append(contract.symbol)

        return {
            "success": True,
            "added": success_count,
            "failed": len(failed),
            "failed_symbols": failed
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004, log_level="info")
