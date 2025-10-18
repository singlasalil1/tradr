"""
Authentication API Server
Handles user authentication with Google OAuth and session management
"""

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import logging
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
import requests

# Load environment variables
load_dotenv()

# Add database to path
sys.path.insert(0, str(Path(__file__).parent / "database"))
from auth_db_helper import (
    init_auth_db,
    create_user,
    get_user_by_id,
    get_user_by_google_id,
    create_session,
    validate_session,
    delete_session,
    cleanup_expired_sessions,
    create_strategy,
    get_user_strategies,
    get_strategy_by_id,
    update_strategy,
    delete_strategy,
    save_backtest_result,
    get_user_backtests
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize database
init_auth_db()

# Google OAuth configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

if not GOOGLE_CLIENT_ID:
    logger.warning("GOOGLE_CLIENT_ID not set - Google authentication will not work")

# Initialize FastAPI app
app = FastAPI(
    title="Authentication API",
    description="User authentication and session management",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============= PYDANTIC MODELS =============

class GoogleAuthRequest(BaseModel):
    token: str = Field(..., description="Google ID token")

class AuthResponse(BaseModel):
    success: bool
    session_token: Optional[str] = None
    user: Optional[Dict] = None
    message: Optional[str] = None

class StrategyRequest(BaseModel):
    name: str
    symbol: str
    description: Optional[str] = None
    strategyType: str = Field(default="equity", description="equity or options")
    entryConditions: Optional[List[Dict]] = []
    exitConditions: Optional[List[Dict]] = []
    indicators: Optional[Dict] = {}
    riskManagement: Optional[Dict] = {}
    broker: Optional[Dict] = {}
    legs: Optional[List[Dict]] = []
    underlying: Optional[str] = None
    expiryDate: Optional[str] = None

class BacktestRequest(BaseModel):
    strategy_id: str
    start_date: str
    end_date: str
    initial_capital: float
    results: Dict
    execution_time_ms: Optional[float] = None

# ============= AUTHENTICATION MIDDLEWARE =============

async def get_current_user(authorization: Optional[str] = Header(None)):
    """Dependency to get current authenticated user"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")

    # Extract token (Bearer <token>)
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    session_token = parts[1]

    # Validate session
    session_data = validate_session(session_token)
    if not session_data:
        raise HTTPException(status_code=401, detail="Invalid or expired session")

    return {
        "user_id": session_data["user_id"],
        "email": session_data["email"],
        "name": session_data["name"]
    }

# ============= AUTH ENDPOINTS =============

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "authentication"}

@app.post("/auth/google", response_model=AuthResponse)
async def google_auth(request: GoogleAuthRequest):
    """Authenticate user with Google OAuth token"""
    try:
        # Verify Google token
        idinfo = id_token.verify_oauth2_token(
            request.token,
            google_requests.Request(),
            GOOGLE_CLIENT_ID
        )

        # Get user info
        google_id = idinfo['sub']
        email = idinfo.get('email')
        name = idinfo.get('name', email)
        picture = idinfo.get('picture')

        if not email:
            raise HTTPException(status_code=400, detail="Email not provided by Google")

        # Create or update user
        user = create_user(email, name, google_id, picture)
        if not user:
            raise HTTPException(status_code=500, detail="Failed to create user")

        # Create session
        session_token = create_session(user['id'], expires_in_hours=24 * 7)  # 7 days
        if not session_token:
            raise HTTPException(status_code=500, detail="Failed to create session")

        return AuthResponse(
            success=True,
            session_token=session_token,
            user={
                "id": user['id'],
                "email": user['email'],
                "name": user['name'],
                "picture": user['picture']
            }
        )

    except ValueError as e:
        # Invalid token
        logger.error(f"Invalid Google token: {e}")
        raise HTTPException(status_code=401, detail="Invalid Google token")
    except Exception as e:
        logger.error(f"Google auth error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/logout")
async def logout(current_user: Dict = Depends(get_current_user),
                authorization: Optional[str] = Header(None)):
    """Logout user (delete session)"""
    try:
        session_token = authorization.split()[1]
        delete_session(session_token)
        return {"success": True, "message": "Logged out successfully"}
    except Exception as e:
        logger.error(f"Logout error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/auth/me")
async def get_current_user_info(current_user: Dict = Depends(get_current_user)):
    """Get current authenticated user info"""
    user = get_user_by_id(current_user["user_id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "success": True,
        "user": {
            "id": user['id'],
            "email": user['email'],
            "name": user['name'],
            "picture": user['picture'],
            "created_at": user['created_at']
        }
    }

# ============= STRATEGY ENDPOINTS =============

@app.post("/strategies")
async def create_user_strategy(
    request: StrategyRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Create a new strategy for current user"""
    try:
        strategy_id = create_strategy(current_user["user_id"], request.dict())
        if not strategy_id:
            raise HTTPException(status_code=500, detail="Failed to create strategy")

        return {
            "success": True,
            "strategy_id": strategy_id,
            "message": "Strategy created successfully"
        }
    except Exception as e:
        logger.error(f"Error creating strategy: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/strategies")
async def get_strategies(
    strategy_type: Optional[str] = None,
    current_user: Dict = Depends(get_current_user)
):
    """Get all strategies for current user"""
    try:
        strategies = get_user_strategies(current_user["user_id"], strategy_type)
        return {
            "success": True,
            "strategies": strategies,
            "total": len(strategies)
        }
    except Exception as e:
        logger.error(f"Error getting strategies: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/strategies/{strategy_id}")
async def get_strategy(
    strategy_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Get a specific strategy"""
    try:
        strategy = get_strategy_by_id(strategy_id, current_user["user_id"])
        if not strategy:
            raise HTTPException(status_code=404, detail="Strategy not found")

        return {
            "success": True,
            "strategy": strategy
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting strategy: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/strategies/{strategy_id}")
async def update_user_strategy(
    strategy_id: str,
    request: StrategyRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Update an existing strategy"""
    try:
        success = update_strategy(strategy_id, current_user["user_id"], request.dict())
        if not success:
            raise HTTPException(status_code=404, detail="Strategy not found or unauthorized")

        return {
            "success": True,
            "message": "Strategy updated successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating strategy: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/strategies/{strategy_id}")
async def delete_user_strategy(
    strategy_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Delete a strategy"""
    try:
        success = delete_strategy(strategy_id, current_user["user_id"])
        if not success:
            raise HTTPException(status_code=404, detail="Strategy not found or unauthorized")

        return {
            "success": True,
            "message": "Strategy deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting strategy: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= BACKTEST ENDPOINTS =============

@app.post("/backtests")
async def save_backtest(
    request: BacktestRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Save backtest results"""
    try:
        backtest_id = save_backtest_result(
            current_user["user_id"],
            request.strategy_id,
            request.dict()
        )

        if not backtest_id:
            raise HTTPException(status_code=500, detail="Failed to save backtest")

        return {
            "success": True,
            "backtest_id": backtest_id,
            "message": "Backtest saved successfully"
        }
    except Exception as e:
        logger.error(f"Error saving backtest: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/backtests")
async def get_backtests(
    strategy_id: Optional[str] = None,
    current_user: Dict = Depends(get_current_user)
):
    """Get backtest results for current user"""
    try:
        backtests = get_user_backtests(current_user["user_id"], strategy_id)
        return {
            "success": True,
            "backtests": backtests,
            "total": len(backtests)
        }
    except Exception as e:
        logger.error(f"Error getting backtests: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= ADMIN ENDPOINTS =============

@app.post("/admin/cleanup-sessions")
async def admin_cleanup_sessions():
    """Cleanup expired sessions (admin endpoint)"""
    try:
        cleanup_expired_sessions()
        return {"success": True, "message": "Expired sessions cleaned up"}
    except Exception as e:
        logger.error(f"Error cleaning up sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn

    host = os.getenv("AUTH_API_HOST", "0.0.0.0")
    port = int(os.getenv("AUTH_API_PORT", "8005"))

    logger.info(f"Starting authentication API on {host}:{port}")
    uvicorn.run(app, host=host, port=port, log_level="info")
