"""
Central MCP Server for Algo Bot Ecosystem
Connects AI Analyzer Bot and Stock Discovery Service with NLP-based prompts
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
import logging
import asyncio
import aiohttp
from datetime import datetime
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Central MCP Server",
    description="Central orchestration server for AI-driven trading ecosystem",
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

# Service endpoints configuration
SERVICES = {
    "ai_analyzer": {
        "base_url": "http://localhost:8001",
        "name": "AI Analyzer Bot",
        "status": "unknown"
    },
    "stock_discovery": {
        "base_url": "http://localhost:8002",
        "name": "Stock Discovery Service",
        "status": "unknown"
    }
}

# Pydantic models for requests/responses
class NLPPromptRequest(BaseModel):
    prompt: str = Field(..., description="Natural language prompt")
    context: Optional[Dict[str, Any]] = Field(default={}, description="Additional context")

class ServiceCommand(BaseModel):
    service: str = Field(..., description="Target service name")
    action: str = Field(..., description="Action to perform")
    parameters: Dict[str, Any] = Field(default={}, description="Action parameters")

class AnalysisRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol to analyze")
    include_news: bool = Field(default=True, description="Include news analysis")
    include_screening: bool = Field(default=False, description="Include stock screening")
    screening_criteria: Optional[Dict[str, Any]] = Field(default=None, description="Screening criteria")

class ComprehensiveAnalysisResponse(BaseModel):
    success: bool
    symbol: str
    analysis: Dict[str, Any]
    market_data: Optional[Dict[str, Any]] = None
    similar_stocks: Optional[List[Dict[str, Any]]] = None
    signals: Optional[List[Dict[str, Any]]] = None
    hft_config: Optional[Dict[str, Any]] = None
    timestamp: str

# Helper functions for service communication
async def call_service(service_name: str, endpoint: str, method: str = "GET", data: Optional[Dict] = None) -> Dict[str, Any]:
    """Make HTTP call to a service"""
    if service_name not in SERVICES:
        raise ValueError(f"Unknown service: {service_name}")

    base_url = SERVICES[service_name]["base_url"]
    url = f"{base_url}{endpoint}"

    try:
        async with aiohttp.ClientSession() as session:
            if method.upper() == "GET":
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        raise HTTPException(status_code=response.status, detail=error_text)
            elif method.upper() == "POST":
                async with session.post(url, json=data) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        raise HTTPException(status_code=response.status, detail=error_text)
    except aiohttp.ClientError as e:
        logger.error(f"Failed to connect to {service_name}: {e}")
        raise HTTPException(status_code=503, detail=f"Service {service_name} unavailable")

async def check_service_health(service_name: str) -> bool:
    """Check if a service is healthy"""
    try:
        response = await call_service(service_name, "/health")
        return response.get("status") == "healthy"
    except:
        return False

# Enhanced NLP prompt parsing functions
def extract_stock_symbol(prompt: str) -> Optional[str]:
    """Enhanced stock symbol extraction"""
    import re

    # Check for common symbols first (exact matches including company names)
    symbol_mappings = {
        "AAPL": "AAPL", "APPLE": "AAPL",
        "TSLA": "TSLA", "TESLA": "TSLA",
        "GOOGL": "GOOGL", "GOOGLE": "GOOGL",
        "MSFT": "MSFT", "MICROSOFT": "MSFT",
        "AMZN": "AMZN", "AMAZON": "AMZN",
        "NVDA": "NVDA", "NVIDIA": "NVDA",
        "META": "META", "FACEBOOK": "META",
        "NFLX": "NFLX", "NETFLIX": "NFLX",
        "UBER": "UBER", "LYFT": "LYFT", "SNAP": "SNAP",
        "TWITTER": "TWTR", "X": "TWTR"
    }

    # Look for ticker symbols in parentheses first
    paren_match = re.search(r'\(([A-Z]{1,5})\)', prompt)
    if paren_match:
        return paren_match.group(1)

    # Check for explicit ticker symbols (all caps, 2-5 letters, often standalone)
    ticker_pattern = re.findall(r'\b([A-Z]{2,5})\b', prompt)
    for ticker in ticker_pattern:
        if ticker in symbol_mappings:
            return symbol_mappings[ticker]
        # Additional validation for ticker-like patterns
        elif ticker not in ["WHAT", "WHERE", "WHEN", "WHO", "HOW", "TELL", "SHOW", "GET", "FOR", "THE", "AND", "OR", "BUT", "DATA", "PRICE", "ABOUT", "WITH", "FROM", "THIS", "THAT", "THEY", "THEM", "HAVE", "WILL", "BEEN", "WERE", "WAS", "ARE", "CAN", "DON'T", "WON'T", "ALL", "ANY", "YOU", "YOUR", "OUR", "TOP", "NEW", "OLD", "BIG", "LOW", "HIGH", "NOW", "OUT", "OFF", "OVER", "UNDER", "BOTH", "EACH", "MOST", "SOME", "MORE", "LESS", "VERY", "TOO", "ALSO", "JUST", "ONLY", "THAN", "SUCH", "INTO", "ONTO", "UPON", "BACK", "DOWN", "LEFT", "RIGHT", "SIDE", "NEXT", "LAST", "FIRST", "BEST", "GOOD", "BAD"]:
            return ticker

    # Check for company names in the mappings
    words = prompt.upper().split()
    for word in words:
        clean_word = word.strip(".,!?();")
        if clean_word in symbol_mappings:
            return symbol_mappings[clean_word]

    return None

def extract_search_query(prompt: str) -> str:
    """Extract search query from prompt"""
    prompt_lower = prompt.lower()

    # Remove common words and extract meaningful terms
    search_indicators = ["search", "find", "discover", "look", "show", "get", "about", "for", "on", "tell", "give"]
    stock_keywords = ["stock", "stocks", "company", "companies", "share", "shares", "equity"]
    common_words = ["the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "me", "my", "your", "our", "this", "that", "some", "any", "all"]

    words = prompt.split()
    filtered_words = []

    # Look for meaningful content after search indicators
    found_indicator = False
    skip_next = False

    for i, word in enumerate(words):
        clean_word = word.strip(".,!?();").lower()

        if skip_next:
            skip_next = False
            continue

        if clean_word in search_indicators:
            found_indicator = True
            # Skip "me" if it comes after "show" or "tell"
            if i + 1 < len(words) and words[i + 1].lower() == "me":
                skip_next = True
            continue
        elif clean_word in stock_keywords:
            continue
        elif clean_word in common_words and found_indicator:
            continue
        elif found_indicator or not filtered_words:
            # Only add meaningful words
            if clean_word not in search_indicators + stock_keywords + common_words and len(clean_word) > 1:
                filtered_words.append(word.strip(".,!?();"))

    # If we got nothing, try a different approach
    if not filtered_words:
        # Look for company names or meaningful terms
        for word in words:
            clean_word = word.strip(".,!?();").lower()
            if (len(clean_word) > 2 and
                clean_word not in search_indicators + stock_keywords + common_words and
                not clean_word.isupper()):  # Skip ticker symbols
                filtered_words.append(word.strip(".,!?();"))

    return " ".join(filtered_words[:5])  # Limit to 5 words

def extract_screening_criteria(prompt: str) -> Dict[str, Any]:
    """Extract screening criteria from prompt"""
    prompt_lower = prompt.lower()
    criteria = {"limit": 50}

    # Sector detection
    sector_mapping = {
        "tech": "Technology", "technology": "Technology", "software": "Technology",
        "health": "Healthcare", "healthcare": "Healthcare", "medical": "Healthcare", "pharma": "Healthcare", "pharmaceutical": "Healthcare",
        "finance": "Financial Services", "financial": "Financial Services", "bank": "Financial Services", "banking": "Financial Services",
        "energy": "Energy", "oil": "Energy", "gas": "Energy",
        "retail": "Consumer Cyclical", "consumer": "Consumer Cyclical",
        "industrial": "Industrials", "manufacturing": "Industrials",
        "real estate": "Real Estate", "reit": "Real Estate",
        "utility": "Utilities", "utilities": "Utilities"
    }

    detected_sectors = []
    for keyword, sector in sector_mapping.items():
        if keyword in prompt_lower and sector not in detected_sectors:
            detected_sectors.append(sector)

    if detected_sectors:
        criteria["sectors"] = detected_sectors

    # Price range detection
    import re
    price_pattern = r'\$?(\d+(?:\.\d+)?)\s*(?:to|-)?\s*\$?(\d+(?:\.\d+)?)?'
    price_matches = re.findall(price_pattern, prompt)

    if price_matches:
        for match in price_matches:
            min_price, max_price = match
            if min_price:
                criteria["min_price"] = float(min_price)
            if max_price:
                criteria["max_price"] = float(max_price)

    # Market cap keywords
    if any(word in prompt_lower for word in ["large cap", "large-cap", "big"]):
        criteria["min_market_cap"] = 10000000000  # 10B+
    elif any(word in prompt_lower for word in ["mid cap", "mid-cap", "medium"]):
        criteria["min_market_cap"] = 2000000000   # 2B+
        criteria["max_market_cap"] = 10000000000  # Under 10B
    elif any(word in prompt_lower for word in ["small cap", "small-cap", "small"]):
        criteria["max_market_cap"] = 2000000000   # Under 2B

    # Volume criteria
    if any(word in prompt_lower for word in ["high volume", "active", "liquid"]):
        criteria["min_volume"] = 1000000

    return criteria

def parse_nlp_prompt(prompt: str) -> List[ServiceCommand]:
    """Enhanced natural language prompt parsing with better stock discovery routing"""
    prompt_lower = prompt.lower()
    commands = []

    # Extract symbol for potential use
    symbol = extract_stock_symbol(prompt)

    # Enhanced pattern matching for stock discovery
    stock_discovery_keywords = [
        # Search patterns
        "search", "find", "discover", "look for", "show me", "get me", "tell me about",
        "what is", "who is", "which", "where", "how",
        # Market data patterns
        "price", "market data", "stock data", "quote", "current price", "trading",
        "volume", "market cap", "valuation",
        # Discovery patterns
        "trending", "hot", "popular", "movers", "gainers", "losers", "active",
        "top", "best", "worst", "rising", "falling",
        # Screening patterns
        "screen", "filter", "criteria", "stocks that", "companies that",
        "stocks with", "companies with", "stocks under", "stocks over",
        "cheap", "expensive", "undervalued", "overvalued",
        # Sector/industry patterns
        "tech stocks", "healthcare stocks", "energy stocks", "bank stocks",
        "sector", "industry", "companies in",
        # General stock queries
        "stock", "stocks", "company", "companies", "shares", "equity",
        "ticker", "symbol", "instrument"
    ]

    # Check if this is primarily a stock discovery question
    is_stock_discovery = any(keyword in prompt_lower for keyword in stock_discovery_keywords)

    # Specific routing logic

    # 1. Market data requests (prioritize stock discovery)
    if symbol and any(word in prompt_lower for word in ["price", "quote", "market data", "current", "trading"]):
        commands.append(ServiceCommand(
            service="stock_discovery",
            action="market_data",
            parameters={"symbol": symbol}
        ))

    # 2. Instrument details requests
    elif symbol and any(word in prompt_lower for word in ["about", "details", "information", "company", "what is"]):
        commands.append(ServiceCommand(
            service="stock_discovery",
            action="instrument_details",
            parameters={"symbol": symbol}
        ))

    # 3. Search commands (enhanced)
    elif any(word in prompt_lower for word in ["search", "find", "discover", "look for", "show me"]):
        search_query = extract_search_query(prompt)
        if search_query:
            limit = 20 if any(word in prompt_lower for word in ["all", "many", "lots"]) else 10
            commands.append(ServiceCommand(
                service="stock_discovery",
                action="search",
                parameters={"query": search_query, "limit": limit}
            ))

    # 4. Trending/popular stocks
    elif any(word in prompt_lower for word in ["trending", "hot", "popular", "movers", "gainers", "active", "top"]):
        limit = 25
        if "top" in prompt_lower:
            # Extract number after "top"
            import re
            top_match = re.search(r'top\s+(\d+)', prompt_lower)
            if top_match:
                limit = min(int(top_match.group(1)), 100)

        commands.append(ServiceCommand(
            service="stock_discovery",
            action="trending",
            parameters={"limit": limit}
        ))

    # 5. Screening commands (enhanced)
    elif any(word in prompt_lower for word in ["screen", "filter", "criteria", "stocks that", "companies that", "stocks with", "companies with"]):
        criteria = extract_screening_criteria(prompt)
        commands.append(ServiceCommand(
            service="stock_discovery",
            action="screen",
            parameters=criteria
        ))

    # 6. Sector/industry specific queries
    elif any(word in prompt_lower for word in ["tech stocks", "healthcare stocks", "energy stocks", "bank stocks", "sector", "industry"]):
        criteria = extract_screening_criteria(prompt)
        commands.append(ServiceCommand(
            service="stock_discovery",
            action="screen",
            parameters=criteria
        ))

    # 7. General stock questions (default to search if no specific action)
    elif is_stock_discovery and not commands:
        # Extract meaningful terms for search
        search_query = extract_search_query(prompt)
        if search_query:
            commands.append(ServiceCommand(
                service="stock_discovery",
                action="search",
                parameters={"query": search_query, "limit": 10}
            ))
        elif symbol:
            # If we have a symbol but no clear action, get instrument details
            commands.append(ServiceCommand(
                service="stock_discovery",
                action="instrument_details",
                parameters={"symbol": symbol}
            ))

    # 8. News analysis commands (only if specifically mentioned or clear analysis intent)
    if symbol and any(word in prompt_lower for word in ["analyze", "analysis", "sentiment", "news", "earnings"]):
        commands.append(ServiceCommand(
            service="ai_analyzer",
            action="analyze",
            parameters={"symbol": symbol}
        ))

    return commands

# Main API Endpoints

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/status")
async def get_status():
    """Get status of all connected services"""
    service_status = {}

    for service_name, config in SERVICES.items():
        is_healthy = await check_service_health(service_name)
        service_status[service_name] = {
            "name": config["name"],
            "base_url": config["base_url"],
            "status": "healthy" if is_healthy else "unavailable"
        }

    return {
        "mcp_server": "healthy",
        "services": service_status,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/nlp")
async def process_nlp_prompt(request: NLPPromptRequest):
    """Process natural language prompt and execute appropriate actions"""
    try:
        logger.info(f"Processing NLP prompt: '{request.prompt}'")

        # Parse the prompt into commands
        commands = parse_nlp_prompt(request.prompt)
        logger.info(f"Parsed {len(commands)} commands: {[f'{cmd.service}:{cmd.action}' for cmd in commands]}")

        if not commands:
            logger.warning(f"No commands parsed for prompt: '{request.prompt}'")
            return {
                "success": False,
                "error": "Could not understand the request. Here are some things you can ask:",
                "suggestions": [
                    "🔍 Search: 'find Apple stocks', 'search for Tesla', 'show me Microsoft'",
                    "📈 Market Data: 'AAPL price', 'current price of Tesla', 'market data for MSFT'",
                    "📊 Trending: 'trending stocks', 'hot stocks today', 'top 10 movers'",
                    "🎯 Screening: 'tech stocks under $100', 'healthcare companies', 'large cap stocks'",
                    "ℹ️ Details: 'tell me about AAPL', 'company information for Tesla'",
                    "📰 Analysis: 'analyze AAPL news', 'sentiment analysis for TSLA'"
                ]
            }

        # Execute commands
        results = {}
        for i, command in enumerate(commands):
            try:
                if command.service == "ai_analyzer":
                    if command.action == "analyze":
                        # Perform analysis
                        result = await call_service("ai_analyzer", "/analyze", "POST", command.parameters)
                        results[f"analysis_{i}"] = result

                elif command.service == "stock_discovery":
                    if command.action == "search":
                        result = await call_service("stock_discovery", "/search", "POST", command.parameters)
                        results[f"search_{i}"] = result
                    elif command.action == "trending":
                        params = command.parameters
                        endpoint = f"/trending?limit={params.get('limit', 25)}"
                        if 'min_volume' in params:
                            endpoint += f"&min_volume={params['min_volume']}"
                        if 'min_change_percent' in params:
                            endpoint += f"&min_change_percent={params['min_change_percent']}"
                        result = await call_service("stock_discovery", endpoint)
                        results[f"trending_{i}"] = result
                    elif command.action == "screen":
                        result = await call_service("stock_discovery", "/screen", "POST", command.parameters)
                        results[f"screening_{i}"] = result
                    elif command.action == "market_data":
                        symbol = command.parameters.get("symbol")
                        if symbol:
                            result = await call_service("stock_discovery", f"/market-data/{symbol}")
                            results[f"market_data_{i}"] = result
                    elif command.action == "instrument_details":
                        symbol = command.parameters.get("symbol")
                        if symbol:
                            result = await call_service("stock_discovery", f"/instrument/{symbol}")
                            results[f"instrument_{i}"] = result

            except Exception as e:
                logger.error(f"Error executing command {i}: {e}")
                results[f"error_{i}"] = {"error": str(e)}

        # Flatten results for easier consumption
        flattened_results = {}
        for key, value in results.items():
            if isinstance(value, dict) and value.get("success"):
                # Extract the actual data from successful responses
                if "stocks" in value:  # Trending data
                    flattened_results["trending_stocks"] = value["stocks"]
                    flattened_results["trending_total"] = value.get("total", len(value["stocks"]))
                elif "results" in value:  # Search results
                    flattened_results["search_results"] = value["results"]
                    flattened_results["search_total"] = value.get("total", len(value["results"]))
                elif "instrument" in value:  # Instrument details
                    flattened_results["instrument"] = value["instrument"]
                elif "data" in value:  # Market data
                    flattened_results["market_data"] = value["data"]
                else:
                    # Keep original structure for other responses
                    flattened_results[key] = value
            else:
                # Keep errors and other responses as-is
                flattened_results[key] = value

        return {
            "success": True,
            "prompt": request.prompt,
            "commands_executed": len(commands),
            "results": results,  # Keep original for compatibility
            "data": flattened_results,  # Simplified structure
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Error processing NLP prompt: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/comprehensive-analysis", response_model=ComprehensiveAnalysisResponse)
async def comprehensive_analysis(request: AnalysisRequest):
    """Perform comprehensive analysis using both services"""
    try:
        symbol = request.symbol.upper()
        analysis_data = {}

        # 1. Get market data
        try:
            market_data = await call_service("stock_discovery", f"/market-data/{symbol}")
            analysis_data["market_data"] = market_data.get("data", {})
        except Exception as e:
            logger.warning(f"Could not get market data for {symbol}: {e}")
            analysis_data["market_data"] = None

        # 2. News analysis if requested
        if request.include_news:
            try:
                news_analysis = await call_service("ai_analyzer", "/analyze", "POST", {
                    "symbol": symbol,
                    "limit": 10
                })
                analysis_data["news_analysis"] = news_analysis

                # Generate signals
                if news_analysis.get("success") and news_analysis.get("analysis_results"):
                    signals = await call_service("ai_analyzer", "/generate-signals", "POST", {
                        "symbol": symbol,
                        "analysis_results": news_analysis["analysis_results"]
                    })
                    analysis_data["signals"] = signals.get("signals", [])

            except Exception as e:
                logger.warning(f"Could not perform news analysis for {symbol}: {e}")
                analysis_data["news_analysis"] = None

        # 3. Find similar stocks if screening requested
        if request.include_screening:
            try:
                # Get instrument details first
                instrument = await call_service("stock_discovery", f"/instrument/{symbol}")

                if instrument.get("success"):
                    sector = instrument["instrument"]["sector"]

                    # Screen for similar stocks in same sector
                    screening_criteria = request.screening_criteria or {
                        "sectors": [sector] if sector else [],
                        "limit": 10
                    }

                    similar_stocks = await call_service("stock_discovery", "/screen", "POST", screening_criteria)
                    analysis_data["similar_stocks"] = similar_stocks.get("stocks", [])

            except Exception as e:
                logger.warning(f"Could not perform screening for {symbol}: {e}")
                analysis_data["similar_stocks"] = None

        # 4. Generate HFT config if we have signals
        if analysis_data.get("signals") and analysis_data.get("news_analysis"):
            try:
                hft_config = await call_service("ai_analyzer", "/generate-hft-config", "POST", {
                    "symbol": symbol,
                    "analysis_results": analysis_data["news_analysis"]["analysis_results"],
                    "signals": analysis_data["signals"],
                    "exchange": "NSE"
                })
                analysis_data["hft_config"] = hft_config.get("config", {})
            except Exception as e:
                logger.warning(f"Could not generate HFT config for {symbol}: {e}")
                analysis_data["hft_config"] = None

        return ComprehensiveAnalysisResponse(
            success=True,
            symbol=symbol,
            analysis=analysis_data,
            market_data=analysis_data.get("market_data"),
            similar_stocks=analysis_data.get("similar_stocks"),
            signals=analysis_data.get("signals"),
            hft_config=analysis_data.get("hft_config"),
            timestamp=datetime.now().isoformat()
        )

    except Exception as e:
        logger.error(f"Error in comprehensive analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/initialize-services")
async def initialize_all_services():
    """Initialize all connected services"""
    results = {}

    for service_name in SERVICES.keys():
        try:
            result = await call_service(service_name, "/initialize", "POST")
            results[service_name] = {"success": True, "result": result}
        except Exception as e:
            results[service_name] = {"success": False, "error": str(e)}

    return {
        "success": True,
        "services_initialized": results,
        "timestamp": datetime.now().isoformat()
    }

# Debug endpoints for troubleshooting
@app.post("/debug/parse")
async def debug_parse_prompt(request: NLPPromptRequest):
    """Debug endpoint to see how prompts are parsed"""
    try:
        commands = parse_nlp_prompt(request.prompt)

        return {
            "prompt": request.prompt,
            "commands_parsed": len(commands),
            "commands": [
                {
                    "service": cmd.service,
                    "action": cmd.action,
                    "parameters": cmd.parameters
                }
                for cmd in commands
            ],
            "debug_info": {
                "prompt_lower": request.prompt.lower(),
                "contains_trending_keywords": any(word in request.prompt.lower() for word in ["trending", "hot", "popular", "movers", "gainers", "active", "top"])
            }
        }
    except Exception as e:
        logger.error(f"Error in debug parse: {e}")
        return {"error": str(e)}

@app.get("/debug/test-trending")
async def debug_test_trending():
    """Debug endpoint to test trending functionality"""
    try:
        # Test direct call to stock discovery
        result = await call_service("stock_discovery", "/trending?limit=5")
        return {
            "direct_call": result,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error in debug trending: {e}")
        return {"error": str(e)}

# Simple endpoint that might work better with chatbots
@app.get("/simple/trending")
async def simple_trending(limit: int = 10):
    """Simple trending endpoint with minimal response"""
    try:
        result = await call_service("stock_discovery", f"/trending?limit={limit}")

        if result.get("success") and result.get("stocks"):
            # Return simplified format
            return {
                "success": True,
                "stocks": result["stocks"][:limit],
                "count": len(result["stocks"][:limit])
            }
        else:
            return {"success": False, "error": "No trending data available"}

    except Exception as e:
        logger.error(f"Error in simple trending: {e}")
        return {"success": False, "error": str(e)}

@app.post("/simple/nlp")
async def simple_nlp(request: NLPPromptRequest):
    """Simplified NLP endpoint with flattened response"""
    try:
        # Check for trending request
        prompt_lower = request.prompt.lower()
        if any(word in prompt_lower for word in ["trending", "hot", "popular", "movers"]):
            return await simple_trending(10)

        # For other requests, use normal processing but return simplified format
        response = await process_nlp_prompt(request)
        if response.get("success") and response.get("data"):
            return response["data"]

        return response

    except Exception as e:
        logger.error(f"Error in simple NLP: {e}")
        return {"success": False, "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")