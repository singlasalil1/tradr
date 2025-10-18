# Central MCP Server

The Central Model Context Protocol (MCP) Server for the Algo Bot ecosystem. This server orchestrates communication between AI Analyzer Bot and Stock Discovery Service using natural language prompts.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd central-mcp-server
pip install -r requirements.txt
```

### 2. Start All Services
Start services in this order:

**Terminal 1 - AI Analyzer Bot:**
```bash
cd ai-bot
python start_api.py
# Runs on http://localhost:8001
```

**Terminal 2 - Stock Discovery Service:**
```bash
cd stock-discovery-service
python start_api.py
# Runs on http://localhost:8002
```

**Terminal 3 - Central MCP Server:**
```bash
cd central-mcp-server
python start_mcp.py
# Runs on http://localhost:8000
```

### 3. Test the System
```bash
# Check all services are running
curl http://localhost:8000/status

# Initialize all services
curl -X POST http://localhost:8000/initialize-services
```

## 🧠 Natural Language Interface

The MCP server accepts natural language prompts and converts them into appropriate API calls:

### Example Prompts:

**News Analysis:**
```bash
curl -X POST http://localhost:8000/nlp \
  -H "Content-Type: application/json" \
  -d '{"prompt": "analyze AAPL news sentiment"}'
```

**Stock Discovery:**
```bash
curl -X POST http://localhost:8000/nlp \
  -H "Content-Type: application/json" \
  -d '{"prompt": "find trending stocks"}'
```

**Stock Search:**
```bash
curl -X POST http://localhost:8000/nlp \
  -H "Content-Type: application/json" \
  -d '{"prompt": "search for Apple"}'
```

**Stock Screening:**
```bash
curl -X POST http://localhost:8000/nlp \
  -H "Content-Type: application/json" \
  -d '{"prompt": "screen technology stocks"}'
```

## 📡 API Endpoints

### Core Endpoints

- `GET /health` - Health check
- `GET /status` - Status of all connected services
- `POST /initialize-services` - Initialize all services
- `POST /nlp` - Process natural language prompts
- `POST /comprehensive-analysis` - Full analysis workflow

### Comprehensive Analysis

Performs end-to-end analysis combining multiple services:

```bash
curl -X POST http://localhost:8000/comprehensive-analysis \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "AAPL",
    "include_news": true,
    "include_screening": true,
    "screening_criteria": {
      "sectors": ["Technology"],
      "limit": 10
    }
  }'
```

**Response includes:**
- Market data
- News sentiment analysis
- Trading signals
- Similar stocks
- HFT configuration

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                Central MCP Server                        │
│                (Port 8000)                               │
│  ┌─────────────────┐  ┌─────────────────────────────────┐ │
│  │   NLP Parser    │  │    Service Orchestrator         │ │
│  └─────────────────┘  └─────────────────────────────────┘ │
└─────────────┬───────────────────────┬───────────────────┘
              │                       │
              ▼                       ▼
┌─────────────────────┐   ┌─────────────────────────────┐
│   AI Analyzer Bot   │   │  Stock Discovery Service    │
│    (Port 8001)      │   │      (Port 8002)            │
│  ┌───────────────┐  │   │  ┌─────────────────────────┐ │
│  │ News Analysis │  │   │  │  Stock Screening        │ │
│  │ FinBERT       │  │   │  │  Market Data            │ │
│  │ Signals Gen   │  │   │  │  Trending Stocks        │ │
│  │ HFT Config    │  │   │  │  Search                 │ │
│  └───────────────┘  │   │  └─────────────────────────┘ │
└─────────────────────┘   └─────────────────────────────┘
```

## 🔗 Service Integration

The MCP server automatically:

1. **Routes requests** to appropriate services
2. **Combines results** from multiple services
3. **Handles initialization** of all services
4. **Provides unified responses** to complex queries
5. **Manages error handling** across services

## 🗣️ Supported Natural Language Patterns

| Pattern | Action | Example |
|---------|--------|---------|
| `analyze [SYMBOL]` | News sentiment analysis | "analyze TSLA" |
| `search for [COMPANY]` | Stock search | "search for Tesla" |
| `trending stocks` | Get trending stocks | "show me trending stocks" |
| `screen [SECTOR] stocks` | Stock screening | "screen technology stocks" |

## 🚦 Status Monitoring

Check system health:
```bash
curl http://localhost:8000/status
```

Returns status of all services and their connectivity.

## 🔧 Configuration

Services are configured in `mcp_server.py`:

```python
SERVICES = {
    "ai_analyzer": {
        "base_url": "http://localhost:8001",
        "name": "AI Analyzer Bot"
    },
    "stock_discovery": {
        "base_url": "http://localhost:8002",
        "name": "Stock Discovery Service"
    }
}
```

Modify ports and URLs as needed for your deployment.