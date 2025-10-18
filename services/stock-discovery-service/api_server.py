"""
Clean API Server for Stock Discovery Service
Provides REST endpoints for stock discovery, screening, and market data
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import database helper
sys.path.insert(0, str(Path(__file__).parent / "database"))
try:
    from database.db_helper import search_stocks as db_search_stocks, get_stock_by_symbol, increment_popularity, insert_stock
except ImportError:
    from db_helper import search_stocks as db_search_stocks, get_stock_by_symbol, increment_popularity, insert_stock

# Import yfinance for fallback
try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False
    logger.warning("yfinance not available - fallback to external API disabled")

try:
    from src.services.stock_discovery_service import StockDiscoveryService
    from src.services.yfinance_provider import YFinanceProvider
    from src.cache.cache_config import CacheConfig
    from src.models.instrument import (
        Instrument, MarketData, ScreenerCriteria, ScreenerResult,
        InstrumentType, MarketStatus
    )
except ImportError:
    # Fallback imports if running from different directory
    from services.stock_discovery_service import StockDiscoveryService
    from services.yfinance_provider import YFinanceProvider
    from cache.cache_config import CacheConfig
    from models.instrument import (
        Instrument, MarketData, ScreenerCriteria, ScreenerResult,
        InstrumentType, MarketStatus
    )

# Configure logging
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=getattr(logging, log_level))
logger = logging.getLogger(__name__)

# Load configuration from environment
def get_cache_config() -> CacheConfig:
    """Create cache configuration from environment variables."""
    return CacheConfig(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        db=int(os.getenv("REDIS_DB", "0")),
        password=os.getenv("REDIS_PASSWORD") or None,
        instrument_details_ttl=int(os.getenv("INSTRUMENT_DETAILS_TTL", "86400")),
        market_data_ttl=int(os.getenv("MARKET_DATA_TTL", "300")),
        search_results_ttl=int(os.getenv("SEARCH_RESULTS_TTL", "3600")),
        screening_results_ttl=int(os.getenv("SCREENING_RESULTS_TTL", "900")),
        trending_stocks_ttl=int(os.getenv("TRENDING_STOCKS_TTL", "600")),
        compression_enabled=os.getenv("ENABLE_COMPRESSION", "true").lower() == "true",
        compression_threshold=int(os.getenv("COMPRESSION_THRESHOLD", "1024"))
    )

# Initialize FastAPI app
app = FastAPI(
    title="Stock Discovery Service API",
    description="Stock discovery, screening, and market data service",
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

# Global service instances
discovery_service: Optional[StockDiscoveryService] = None

def fetch_stock_from_yfinance(symbol: str) -> Optional[Dict]:
    """Fetch stock data from yfinance and cache in database"""
    if not YFINANCE_AVAILABLE:
        return None

    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        # Check if valid stock
        if not info.get('symbol') and not info.get('longName'):
            return None

        from datetime import datetime

        # Prepare stock data
        stock_data = {
            'symbol': symbol.upper(),
            'name': info.get('longName', info.get('shortName', symbol)),
            'description': info.get('longBusinessSummary', '')[:500] if info.get('longBusinessSummary') else None,
            'sector': info.get('sector'),
            'industry': info.get('industry'),
            'exchange': info.get('exchange'),
            'market_cap': info.get('marketCap'),
            'country': info.get('country'),
            'website': info.get('website'),
            'logo_url': info.get('logo_url'),
            'current_price': info.get('currentPrice') or info.get('regularMarketPrice'),
            'change_percent': info.get('regularMarketChangePercent'),
            'volume': info.get('volume'),
            'day_high': info.get('dayHigh') or info.get('regularMarketDayHigh'),
            'day_low': info.get('dayLow') or info.get('regularMarketDayLow'),
            'week_52_high': info.get('fiftyTwoWeekHigh'),
            'week_52_low': info.get('fiftyTwoWeekLow'),
            'pe_ratio': info.get('trailingPE') or info.get('forwardPE'),
            'dividend_yield': info.get('dividendYield'),
            'beta': info.get('beta'),
            'eps': info.get('trailingEps'),
            'search_text': f"{symbol.lower()} {info.get('longName', '').lower()}",
            'popularity': 0,
            'last_updated': datetime.now()
        }

        # Insert into database for future searches
        insert_stock(stock_data)
        logger.info(f"Cached new stock from yfinance: {symbol}")

        return stock_data

    except Exception as e:
        logger.error(f"Error fetching {symbol} from yfinance: {e}")
        return None

# Pydantic models for request/response
class SearchRequest(BaseModel):
    query: str = Field(..., description="Search query")
    limit: int = Field(default=10, description="Number of results to return")

class ScreeningRequest(BaseModel):
    min_price: Optional[float] = Field(None, description="Minimum stock price")
    max_price: Optional[float] = Field(None, description="Maximum stock price")
    min_market_cap: Optional[float] = Field(None, description="Minimum market cap")
    max_market_cap: Optional[float] = Field(None, description="Maximum market cap")
    min_volume: Optional[int] = Field(None, description="Minimum volume")
    max_volume: Optional[int] = Field(None, description="Maximum volume")
    sectors: Optional[List[str]] = Field(None, description="Sectors to include")
    countries: Optional[List[str]] = Field(None, description="Countries to include")
    min_change_percent: Optional[float] = Field(None, description="Minimum price change %")
    max_change_percent: Optional[float] = Field(None, description="Maximum price change %")
    exclude_otc: bool = Field(default=True, description="Exclude OTC stocks")
    limit: int = Field(default=50, description="Maximum results")

class TrendingRequest(BaseModel):
    limit: int = Field(default=25, description="Number of trending stocks")
    min_volume: int = Field(default=1000000, description="Minimum volume")
    min_change_percent: float = Field(default=2.0, description="Minimum change %")

class StockResponse(BaseModel):
    symbol: str
    name: str
    price: Optional[float] = None
    change_percent: Optional[float] = None
    volume: Optional[int] = None
    sector: Optional[str] = None
    exchange: Optional[str] = None
    market_cap: Optional[float] = None

class SearchResponse(BaseModel):
    success: bool
    results: List[StockResponse]
    total: int

class TrendingResponse(BaseModel):
    success: bool
    stocks: List[StockResponse]
    total: int
    execution_time_ms: float

class MarketDataResponse(BaseModel):
    success: bool
    symbol: str
    data: Dict[str, Any]

# API Endpoints

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/status")
async def get_status():
    """Get service status"""
    global discovery_service

    return {
        "initialized": discovery_service is not None,
        "providers": list(discovery_service._providers.keys()) if discovery_service else [],
        "default_provider": discovery_service._default_provider if discovery_service else None,
        "stats": discovery_service._stats if discovery_service else {}
    }

@app.post("/initialize")
async def initialize_service():
    """Initialize the stock discovery service with Redis caching"""
    global discovery_service

    try:
        # Get configuration
        enable_redis = os.getenv("ENABLE_REDIS_CACHE", "true").lower() == "true"
        max_workers = int(os.getenv("MAX_WORKERS", "3"))
        cache_config = get_cache_config()

        # Create service instance with Redis caching
        discovery_service = StockDiscoveryService(
            max_workers=max_workers,
            enable_redis_cache=enable_redis,
            cache_config=cache_config
        )

        # Add YFinance provider as default
        yf_provider = YFinanceProvider()
        discovery_service.add_provider("yfinance", yf_provider, is_default=True)

        logger.info(f"Stock discovery service initialized (Redis: {enable_redis})")

        return {
            "success": True,
            "message": f"Stock discovery service initialized with YFinance provider (Redis: {enable_redis})",
            "providers": ["yfinance"],
            "cache_enabled": enable_redis,
            "cache_config": cache_config.__dict__ if enable_redis else None
        }

    except Exception as e:
        logger.error(f"Error initializing service: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search", response_model=SearchResponse)
async def search_stocks(request: SearchRequest):
    """Search for stocks by query using SQLite database with fallback to yfinance"""
    try:
        # First, try SQLite database for fast search
        db_results = db_search_stocks(request.query, request.limit)

        # If no results and query looks like a symbol, try fetching from yfinance
        if not db_results and len(request.query) <= 5 and request.query.isalpha():
            logger.info(f"No DB results for '{request.query}', trying yfinance fallback...")
            fallback_stock = fetch_stock_from_yfinance(request.query)
            if fallback_stock:
                db_results = [fallback_stock]
                logger.info(f"✅ Found and cached {request.query} from yfinance")

        # Convert to response format
        results = []
        for stock in db_results:
            stock_response = StockResponse(
                symbol=stock['symbol'],
                name=stock['name'],
                sector=stock.get('sector'),
                exchange=stock.get('exchange'),
                market_cap=stock.get('market_cap'),
                price=stock.get('current_price'),
                change_percent=stock.get('change_percent'),
                volume=stock.get('volume'),
                description=stock.get('description'),
                # Additional fields if needed
                day_high=stock.get('day_high'),
                day_low=stock.get('day_low'),
                week_52_high=stock.get('week_52_high'),
                week_52_low=stock.get('week_52_low'),
                pe_ratio=stock.get('pe_ratio'),
                dividend_yield=stock.get('dividend_yield'),
                beta=stock.get('beta')
            )
            results.append(stock_response)

        return SearchResponse(
            success=True,
            results=results,
            total=len(results)
        )

    except Exception as e:
        logger.error(f"Error searching stocks: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/trending", response_model=TrendingResponse)
async def get_trending_stocks(
    limit: int = Query(25, description="Number of trending stocks"),
    min_volume: int = Query(1000000, description="Minimum volume"),
    min_change_percent: float = Query(2.0, description="Minimum change %")
):
    """Get trending stocks"""
    global discovery_service

    try:
        if not discovery_service:
            raise HTTPException(status_code=400, detail="Service not initialized")

        # Get trending stocks
        result = discovery_service.discover_trending_stocks(
            limit=limit,
            min_volume=min_volume,
            min_change_percent=min_change_percent
        )

        # Format results
        trending_stocks = []
        for instrument in result.instruments:
            market_data = result.market_data.get(instrument.symbol)

            stock = StockResponse(
                symbol=instrument.symbol,
                name=instrument.name,
                sector=instrument.sector,
                exchange=instrument.exchange,
                market_cap=instrument.market_cap
            )

            if market_data:
                stock.price = market_data.price
                stock.change_percent = market_data.change_percent
                stock.volume = market_data.volume

            trending_stocks.append(stock)

        return TrendingResponse(
            success=True,
            stocks=trending_stocks,
            total=len(trending_stocks),
            execution_time_ms=result.execution_time_ms
        )

    except Exception as e:
        logger.error(f"Error getting trending stocks: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/screen")
async def screen_stocks(request: ScreeningRequest):
    """Screen stocks based on criteria"""
    global discovery_service

    try:
        if not discovery_service:
            raise HTTPException(status_code=400, detail="Service not initialized")

        # Build screening criteria
        criteria = ScreenerCriteria(
            min_price=request.min_price,
            max_price=request.max_price,
            min_market_cap=request.min_market_cap,
            max_market_cap=request.max_market_cap,
            min_volume=request.min_volume,
            max_volume=request.max_volume,
            sectors=request.sectors,
            countries=request.countries,
            min_change_percent=request.min_change_percent,
            max_change_percent=request.max_change_percent,
            exclude_otc=request.exclude_otc,
            limit=min(request.limit, 500)  # Cap at 500
        )

        # Perform screening
        result = discovery_service.screen_stocks(criteria)

        # Format results
        screened_stocks = []
        for instrument in result.instruments:
            market_data = result.market_data.get(instrument.symbol)

            stock = StockResponse(
                symbol=instrument.symbol,
                name=instrument.name,
                sector=instrument.sector,
                exchange=instrument.exchange,
                market_cap=instrument.market_cap
            )

            if market_data:
                stock.price = market_data.price
                stock.change_percent = market_data.change_percent
                stock.volume = market_data.volume

            screened_stocks.append(stock)

        return {
            "success": True,
            "stocks": screened_stocks,
            "total": len(screened_stocks),
            "execution_time_ms": result.execution_time_ms
        }

    except Exception as e:
        logger.error(f"Error screening stocks: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/market-data/{symbol}", response_model=MarketDataResponse)
async def get_market_data(symbol: str):
    """Get current market data for a symbol"""
    global discovery_service

    try:
        if not discovery_service:
            raise HTTPException(status_code=400, detail="Service not initialized")

        # Get default provider
        provider_name = discovery_service._default_provider
        if not provider_name:
            raise HTTPException(status_code=500, detail="No default provider available")

        provider = discovery_service._providers[provider_name]

        # Get market data
        market_data = provider.get_market_data([symbol.upper()])

        if not market_data:
            raise HTTPException(status_code=404, detail=f"No market data found for {symbol}")

        symbol_data = market_data.get(symbol.upper())
        if not symbol_data:
            raise HTTPException(status_code=404, detail=f"No market data found for {symbol}")

        return MarketDataResponse(
            success=True,
            symbol=symbol.upper(),
            data={
                "price": symbol_data.price,
                "volume": symbol_data.volume,
                "change_percent": symbol_data.change_percent,
                "market_cap": symbol_data.market_cap,
                "timestamp": symbol_data.timestamp.isoformat() if symbol_data.timestamp else None
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting market data for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/instrument/{symbol}")
async def get_instrument_details(symbol: str):
    """Get detailed information about a specific instrument"""
    global discovery_service

    try:
        if not discovery_service:
            raise HTTPException(status_code=400, detail="Service not initialized")

        # Search for the specific symbol
        instruments = discovery_service.search_instruments(symbol, limit=1)

        if not instruments:
            raise HTTPException(status_code=404, detail=f"Instrument {symbol} not found")

        instrument = instruments[0]

        # Get market data
        provider = discovery_service._providers[discovery_service._default_provider]
        market_data = provider.get_market_data([instrument.symbol])

        response = {
            "symbol": instrument.symbol,
            "name": instrument.name,
            "sector": instrument.sector,
            "exchange": instrument.exchange,
            "country": instrument.country,
            "market_cap": instrument.market_cap,
            "instrument_type": instrument.instrument_type.value
        }

        if market_data and instrument.symbol in market_data:
            data = market_data[instrument.symbol]
            response.update({
                "price": data.price,
                "volume": data.volume,
                "change_percent": data.change_percent,
                "timestamp": data.timestamp.isoformat() if data.timestamp else None
            })

        return {"success": True, "instrument": response}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting instrument details for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Cache management endpoints
@app.post("/cache/clear")
async def clear_cache():
    """Clear all cache data"""
    global discovery_service

    if not discovery_service:
        raise HTTPException(status_code=400, detail="Service not initialized")

    try:
        discovery_service.clear_cache()
        return {"success": True, "message": "Cache cleared successfully"}

    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/cache/clear/{symbol}")
async def clear_cache_for_symbol(symbol: str):
    """Clear cache for a specific symbol"""
    global discovery_service

    if not discovery_service:
        raise HTTPException(status_code=400, detail="Service not initialized")

    try:
        cleared_count = discovery_service.clear_cache_for_symbol(symbol.upper())
        return {
            "success": True,
            "message": f"Cleared {cleared_count} cache entries for {symbol.upper()}",
            "symbol": symbol.upper(),
            "entries_cleared": cleared_count
        }

    except Exception as e:
        logger.error(f"Error clearing cache for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/cache/stats")
async def get_cache_stats():
    """Get cache statistics"""
    global discovery_service

    if not discovery_service:
        raise HTTPException(status_code=400, detail="Service not initialized")

    try:
        stats = discovery_service.get_service_stats()
        return {"success": True, "stats": stats}

    except Exception as e:
        logger.error(f"Error getting cache stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= FIBONACCI & PATTERN ENDPOINTS =============

@app.get("/fibonacci/{symbol}")
async def get_fibonacci_levels(
    symbol: str,
    period: str = Query("1mo", description="Time period for data"),
    interval: str = Query("1d", description="Data interval")
):
    """
    Get Fibonacci retracement levels and detected patterns for a symbol

    Automatically detects swing high/low and calculates Fibonacci levels
    Also detects chart patterns (Head & Shoulders, Double Top/Bottom, Triangles)
    """
    try:
        from fibonacci_service import calculate_fibonacci_with_pattern
        import yfinance as yf

        # Fetch historical data
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period, interval=interval)

        if hist.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")

        # Convert to OHLCV format
        ohlcv_data = []
        for idx, row in hist.iterrows():
            ohlcv_data.append({
                'timestamp': idx.isoformat(),
                'open': row['Open'],
                'high': row['High'],
                'low': row['Low'],
                'close': row['Close'],
                'volume': row['Volume']
            })

        # Calculate Fibonacci levels and detect patterns
        result = calculate_fibonacci_with_pattern(symbol, ohlcv_data)

        return {
            "success": True,
            "symbol": symbol,
            "data": result
        }

    except Exception as e:
        logger.error(f"Error calculating Fibonacci levels for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/fibonacci/calculate")
async def calculate_custom_fibonacci(
    high: float = Query(..., description="Swing high price"),
    low: float = Query(..., description="Swing low price"),
    direction: str = Query("uptrend", description="Trend direction: uptrend or downtrend")
):
    """
    Calculate Fibonacci levels between two custom price points
    """
    try:
        from fibonacci_service import FibonacciService

        if direction not in ['uptrend', 'downtrend']:
            raise HTTPException(status_code=400, detail="Direction must be 'uptrend' or 'downtrend'")

        levels = FibonacciService.calculate_levels(high, low, direction)

        return {
            "success": True,
            "fibonacci_levels": levels,
            "direction": direction
        }

    except Exception as e:
        logger.error(f"Error calculating custom Fibonacci: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/patterns/{symbol}")
async def detect_patterns(
    symbol: str,
    period: str = Query("3mo", description="Time period for pattern detection"),
    interval: str = Query("1d", description="Data interval")
):
    """
    Detect chart patterns for a symbol

    Detects:
    - Head and Shoulders
    - Double Top/Bottom
    - Triangles (Ascending, Descending, Symmetric)
    """
    try:
        from fibonacci_service import PatternRecognition
        import yfinance as yf

        # Fetch historical data
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period, interval=interval)

        if hist.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")

        # Extract closing prices
        prices = hist['Close'].tolist()

        # Detect all patterns
        patterns = PatternRecognition.detect_all_patterns(prices)

        return {
            "success": True,
            "symbol": symbol,
            "patterns_detected": len(patterns),
            "patterns": patterns,
            "data_points": len(prices)
        }

    except Exception as e:
        logger.error(f"Error detecting patterns for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn

    # Get configuration from environment
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8002"))
    log_level = os.getenv("LOG_LEVEL", "INFO").lower()

    uvicorn.run(app, host=host, port=port, log_level=log_level)