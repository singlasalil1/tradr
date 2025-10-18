# AI Analyzer Bot API Endpoints

## Overview
Clean REST API for news sentiment analysis and trading signal generation.

**Base URL**: `http://localhost:8001`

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
Get analyzer system status
```json
{
  "initialized": true,
  "status": "Ready",
  "available_sources": ["yahoo", "google"],
  "available_modules": ["finbert_sentiment"],
  "performance": {
    "total_analyses": 10,
    "avg_processing_time": 150.5
  }
}
```

### Initialization

#### `POST /initialize`
Initialize the analyzer with FinBERT and news sources
```json
{
  "success": true,
  "message": "Analyzer initialized successfully with FinBERT and 2 real news source(s)",
  "status": {...},
  "sources_added": 2
}
```

### Analysis

#### `POST /analyze`
Analyze news for a stock symbol

**Request:**
```json
{
  "symbol": "AAPL",
  "limit": 10
}
```

**Response:**
```json
{
  "success": true,
  "symbol": "AAPL",
  "total_articles": 10,
  "analysis_results": {
    "finbert_sentiment": {
      "module_name": "finbert_sentiment",
      "confidence": 0.85,
      "sentiment_score": 0.45,
      "sentiment_label": "positive"
    }
  },
  "all_articles": [
    {
      "id": 0,
      "title": "Apple Reports Strong Quarterly Results",
      "content": "...",
      "url": "https://...",
      "sentiment": {
        "score": 0.75,
        "label": "positive",
        "confidence": 0.92
      }
    }
  ],
  "timestamp": "2023-09-28T10:30:00"
}
```

#### `POST /analyze-selected`
Analyze only selected articles

**Request:**
```json
{
  "symbol": "AAPL",
  "selected_articles": [
    {
      "title": "Apple Reports Strong Results",
      "content": "...",
      "url": "https://...",
      "published_date": "2023-09-28T10:00:00Z",
      "source": "yahoo"
    }
  ]
}
```

### Signal Generation

#### `POST /generate-signals`
Generate trading signals from analysis results

**Request:**
```json
{
  "symbol": "AAPL",
  "analysis_results": {
    "finbert_sentiment": {
      "confidence": 0.85,
      "metadata": {
        "sentiment_score": 0.45
      }
    }
  }
}
```

**Response:**
```json
{
  "success": true,
  "symbol": "AAPL",
  "signals": [
    {
      "symbol": "AAPL",
      "signal_type": "BUY",
      "confidence": 0.85,
      "time_horizon": "SHORT_TERM",
      "expected_return": 0.036,
      "risk_score": 0.2,
      "rationale": "Based on sentiment analysis (score: 0.45)"
    }
  ],
  "total_signals": 1
}
```

### HFT Configuration

#### `POST /generate-hft-config`
Generate HFT strategy configuration file

**Request:**
```json
{
  "symbol": "AAPL",
  "analysis_results": {...},
  "signals": [...],
  "exchange": "NSE"
}
```

**Response:**
```json
{
  "success": true,
  "config": {
    "name": "AI_Generated_AAPL_Strategy",
    "yaml": "strategy_name: AI_Generated_AAPL_Strategy\n...",
    "file_path": "/path/to/hftbot/config/ai_generated_aapl_strategy.yaml",
    "metadata": {...}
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

# Initialize analyzer
response = requests.post("http://localhost:8001/initialize")
print(response.json())

# Analyze news
analysis = requests.post("http://localhost:8001/analyze", json={
    "symbol": "AAPL",
    "limit": 5
})
print(analysis.json())

# Generate signals
signals = requests.post("http://localhost:8001/generate-signals", json={
    "symbol": "AAPL",
    "analysis_results": analysis.json()["analysis_results"]
})
print(signals.json())
```