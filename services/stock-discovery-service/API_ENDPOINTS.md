# Stock Discovery Service API Endpoints

## Overview
Clean REST API for stock discovery, screening, and market data.

**Base URL**: `http://localhost:8002`

## Authentication
Currently no authentication required.

## Endpoints

### Health & Status

#### `GET /health`
Health check endpoint
```json
{
  "status": "healthy",
  "timestamp": "2023-09-28T10:30:00"
}
```

#### `GET /status`
Get service status
```json
{
  "initialized": true,
  "providers": ["yfinance"],
  "default_provider": "yfinance",
  "stats": {
    "total_searches": 15,
    "total_screens": 5,
    "cache_hits": 10,
    "cache_misses": 20
  }
}
```

### Initialization

#### `POST /initialize`
Initialize the service with data providers
```json
{
  "success": true,
  "message": "Stock discovery service initialized with YFinance provider",
  "providers": ["yfinance"]
}
```

### Search & Discovery

#### `POST /search`
Search for stocks by query

**Request:**
```json
{
  "query": "Apple",
  "limit": 10
}
```

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "symbol": "AAPL",
      "name": "Apple Inc.",
      "sector": "Technology",
      "exchange": "NASDAQ",
      "market_cap": 3000000000000
    }
  ],
  "total": 1
}
```

#### `GET /trending`
Get trending stocks

**Query Parameters:**
- `limit`: Number of results (default: 25)
- `min_volume`: Minimum trading volume (default: 1000000)
- `min_change_percent`: Minimum price change % (default: 2.0)

**Response:**
```json
{
  "success": true,
  "stocks": [
    {
      "symbol": "TSLA",
      "name": "Tesla Inc.",
      "price": 250.50,
      "change_percent": 5.2,
      "volume": 25000000,
      "sector": "Consumer Cyclical"
    }
  ],
  "total": 25,
  "execution_time_ms": 1250.5
}
```

### Stock Screening

#### `POST /screen`
Screen stocks based on criteria

**Request:**
```json
{
  "min_price": 10.0,
  "max_price": 100.0,
  "min_market_cap": 1000000000,
  "sectors": ["Technology", "Healthcare"],
  "min_change_percent": 2.0,
  "limit": 50
}
```

**Response:**
```json
{
  "success": true,
  "stocks": [
    {
      "symbol": "AAPL",
      "name": "Apple Inc.",
      "price": 175.50,
      "change_percent": 3.2,
      "volume": 50000000,
      "sector": "Technology",
      "market_cap": 3000000000000
    }
  ],
  "total": 25,
  "execution_time_ms": 2100.0
}
```

### Market Data

#### `GET /market-data/{symbol}`
Get current market data for a symbol

**Response:**
```json
{
  "success": true,
  "symbol": "AAPL",
  "data": {
    "price": 175.50,
    "volume": 50000000,
    "change_percent": 3.2,
    "market_cap": 3000000000000,
    "timestamp": "2023-09-28T10:30:00"
  }
}
```

#### `GET /instrument/{symbol}`
Get detailed information about a specific instrument

**Response:**
```json
{
  "success": true,
  "instrument": {
    "symbol": "AAPL",
    "name": "Apple Inc.",
    "sector": "Technology",
    "exchange": "NASDAQ",
    "country": "US",
    "market_cap": 3000000000000,
    "instrument_type": "STOCK",
    "price": 175.50,
    "volume": 50000000,
    "change_percent": 3.2,
    "timestamp": "2023-09-28T10:30:00"
  }
}
```

## Error Handling

All endpoints return standard HTTP status codes:
- `200`: Success
- `400`: Bad Request (invalid parameters)
- `404`: Not Found (no data available)
- `500`: Internal Server Error

Error response format:
```json
{
  "detail": "Error message describing what went wrong"
}
```

## Usage Example

```python
import requests

# Initialize service
response = requests.post("http://localhost:8002/initialize")
print(response.json())

# Search for stocks
search = requests.post("http://localhost:8002/search", json={
    "query": "Apple",
    "limit": 5
})
print(search.json())

# Get trending stocks
trending = requests.get("http://localhost:8002/trending?limit=10")
print(trending.json())

# Screen stocks
screen = requests.post("http://localhost:8002/screen", json={
    "min_price": 50,
    "max_price": 200,
    "sectors": ["Technology"],
    "limit": 20
})
print(screen.json())
```