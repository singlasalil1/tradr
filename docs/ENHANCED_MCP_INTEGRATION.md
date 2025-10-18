# Enhanced MCP Server Stock Discovery Integration

## Overview

The Central MCP Server has been significantly enhanced to provide intelligent routing for stock discovery questions. The server now understands natural language queries and automatically routes them to the appropriate Stock Discovery Service endpoints.

## Key Features

### 🔍 **Smart Query Routing**
The enhanced MCP server automatically detects stock-related questions and routes them to the stock discovery service instead of requiring explicit API calls.

### 🎯 **Comprehensive NLP Understanding**
- **Symbol Recognition**: Detects stock symbols (AAPL, TSLA) and company names (Apple, Tesla)
- **Intent Classification**: Understands different types of requests (search, price, trending, screening)
- **Parameter Extraction**: Automatically extracts relevant parameters from natural language

### 📊 **Supported Query Types**

#### 1. **Market Data Queries**
- `"AAPL price"` → Get current price for Apple
- `"current price of Tesla"` → Get Tesla market data
- `"market data for MSFT"` → Get Microsoft market information

#### 2. **Stock Search**
- `"find Apple stocks"` → Search for Apple-related stocks
- `"search for Tesla"` → Find Tesla company information
- `"show me Netflix"` → Search for Netflix stocks

#### 3. **Trending Stocks**
- `"trending stocks"` → Get top trending stocks
- `"hot stocks today"` → Get popular stocks
- `"top 10 movers"` → Get top 10 trending stocks with custom limit

#### 4. **Stock Screening**
- `"tech stocks under $100"` → Screen technology stocks under $100
- `"healthcare companies"` → Find healthcare sector stocks
- `"large cap stocks"` → Find large cap companies
- `"companies with high volume"` → Screen for high-volume stocks

#### 5. **Company Details**
- `"tell me about AAPL"` → Get detailed Apple company information
- `"company information for Tesla"` → Get Tesla instrument details
- `"what is Microsoft"` → Get Microsoft company details

#### 6. **News Analysis** (AI Analyzer)
- `"analyze AAPL news"` → Perform sentiment analysis on Apple news
- `"sentiment analysis for TSLA"` → Analyze Tesla news sentiment

## Technical Implementation

### Enhanced NLP Functions

#### 1. **Symbol Extraction**
```python
def extract_stock_symbol(prompt: str) -> Optional[str]:
    # Recognizes:
    # - Ticker symbols: AAPL, TSLA, MSFT
    # - Company names: Apple, Tesla, Microsoft
    # - Symbols in parentheses: "Apple (AAPL)"
```

#### 2. **Search Query Extraction**
```python
def extract_search_query(prompt: str) -> str:
    # Extracts meaningful search terms from:
    # - "search for electric vehicle companies" → "electric vehicle"
    # - "find streaming services" → "streaming services"
```

#### 3. **Screening Criteria Extraction**
```python
def extract_screening_criteria(prompt: str) -> Dict[str, Any]:
    # Automatically detects:
    # - Sectors: tech, healthcare, energy, finance
    # - Price ranges: $10-$50, under $100
    # - Market cap: large cap, small cap
    # - Volume: high volume, active trading
```

### Routing Logic

The enhanced parser prioritizes stock discovery actions:

1. **Market Data** - For price/quote requests with symbols
2. **Instrument Details** - For "about" or "information" requests
3. **Search** - For "find", "search", "show me" requests
4. **Trending** - For "trending", "hot", "popular" requests
5. **Screening** - For filtering and criteria-based requests
6. **News Analysis** - Only when explicitly mentioned

### API Integration

The MCP server now handles these new stock discovery actions:

```python
# Market data
await call_service("stock_discovery", f"/market-data/{symbol}")

# Instrument details
await call_service("stock_discovery", f"/instrument/{symbol}")

# Enhanced search with better parameters
await call_service("stock_discovery", "/search", "POST", {
    "query": extracted_query,
    "limit": dynamic_limit
})

# Enhanced trending with parameters
await call_service("stock_discovery", f"/trending?limit={limit}&min_volume={min_vol}")

# Enhanced screening with extracted criteria
await call_service("stock_discovery", "/screen", "POST", extracted_criteria)
```

## Usage Examples

### Before Enhancement (Required explicit commands):
```json
{
  "prompt": "Call stock discovery service search endpoint with query Apple"
}
```

### After Enhancement (Natural language):
```json
{
  "prompt": "find Apple stocks"
}
```

**Response:**
```json
{
  "success": true,
  "prompt": "find Apple stocks",
  "commands_executed": 1,
  "results": {
    "search_0": {
      "success": true,
      "results": [
        {
          "symbol": "AAPL",
          "name": "Apple Inc.",
          "sector": "Technology",
          "exchange": "NASDAQ"
        }
      ]
    }
  }
}
```

## Smart Error Handling

When the system can't understand a request, it provides helpful suggestions:

```json
{
  "success": false,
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
```

## Configuration

The enhanced MCP server maintains the same configuration:

- **Port**: 8000 (Central MCP Server)
- **Stock Discovery Service**: http://localhost:8002
- **AI Analyzer Service**: http://localhost:8001

## Benefits

1. **User-Friendly**: No need to learn API syntax
2. **Intelligent Routing**: Automatically selects the right service and endpoint
3. **Comprehensive Coverage**: Handles all major stock discovery use cases
4. **Flexible Parameters**: Dynamically extracts and applies relevant parameters
5. **Backward Compatible**: Existing API calls still work

## Testing

Run the test suite to verify functionality:

```bash
python3 test_mcp_integration.py
```

The test suite validates:
- ✅ Symbol extraction from various formats
- ✅ Search query extraction and cleaning
- ✅ Screening criteria detection
- ✅ Complete NLP parsing pipeline
- ✅ Proper service routing

## Future Enhancements

- Support for more complex screening criteria
- Integration with additional data providers
- Enhanced company name recognition
- Support for options and derivatives queries
- Real-time streaming data integration

---

**The enhanced MCP server now provides a seamless, intelligent interface that understands natural language stock queries and routes them efficiently to the appropriate stock discovery services.**