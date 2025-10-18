# 🤖 Algo Bot - AI-Driven Trading Ecosystem

A comprehensive **multi-service ecosystem** for AI-driven algorithmic trading with **clean APIs**, **natural language processing**, and **high-frequency trading integration**.

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                Central MCP Server                        │
│                (Port 8000)                               │
│         Natural Language Interface                       │
└─────────────┬───────────────────────┬───────────────────┘
              │                       │
              ▼                       ▼
┌─────────────────────┐   ┌─────────────────────────────┐
│   AI Analyzer Bot   │   │  Stock Discovery Service    │
│    (Port 8001)      │   │      (Port 8002)            │
│                     │   │                             │
│ • News Analysis     │   │ • Stock Search & Discovery  │
│ • FinBERT Sentiment │   │ • Market Data               │
│ • Signal Generation │   │ • Stock Screening           │
│ • HFT Config Gen    │   │ • Trending Analysis         │
└─────────────────────┘   └─────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────┐
│                  HFT Service                             │
│                   (C++)                                  │
│ • Real-time Trading Engine                              │
│ • Order Management System                               │
│ • Risk Management                                       │
│ • Broker Integration (Kite Connect)                     │
└─────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# AI Analyzer Bot
cd ai-bot
pip install -r requirements.txt

# Stock Discovery Service
cd ../stock-discovery-service
pip install -r requirements.txt

# Central MCP Server
cd ../central-mcp-server
pip install -r requirements.txt
```

### 2. Start All Services

**Option A: Start All at Once (Recommended)**
```bash
python start_all_services.py
```

**Option B: Start Individually**
```bash
# Terminal 1 - AI Analyzer Bot
cd ai-bot && python start_api.py

# Terminal 2 - Stock Discovery Service
cd stock-discovery-service && python start_api.py

# Terminal 3 - Central MCP Server
cd central-mcp-server && python start_mcp.py
```

### 3. Verify Services

```bash
curl http://localhost:8000/status
```

## 🧠 Natural Language Interface

The system accepts natural language prompts and automatically routes them to appropriate services:

### Example Commands:

**News Sentiment Analysis:**
```bash
curl -X POST http://localhost:8000/nlp \
  -H "Content-Type: application/json" \
  -d '{"prompt": "analyze AAPL news sentiment"}'
```

**Stock Discovery:**
```bash
curl -X POST http://localhost:8000/nlp \
  -H "Content-Type: application/json" \
  -d '{"prompt": "find trending technology stocks"}'
```

**Comprehensive Analysis:**
```bash
curl -X POST http://localhost:8000/comprehensive-analysis \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "TSLA",
    "include_news": true,
    "include_screening": true
  }'
```

## 📡 Service Details

### 🤖 AI Analyzer Bot (Port 8001)
- **FastAPI-based** news sentiment analysis service
- **FinBERT integration** for financial sentiment
- **Trading signal generation** based on news analysis
- **HFT configuration** generation for C++ trading engine
- **API Documentation:** http://localhost:8001/docs

### 📊 Stock Discovery Service (Port 8002)
- **Stock search and discovery** using multiple data providers
- **Real-time market data** via YFinance
- **Advanced stock screening** with custom criteria
- **Trending stocks identification**
- **API Documentation:** http://localhost:8002/docs

### 🧠 Central MCP Server (Port 8000)
- **Natural language processing** interface
- **Service orchestration** and coordination
- **Cross-service workflow** management
- **Unified response** aggregation
- **API Documentation:** http://localhost:8000/docs

### ⚡ HFT Service (C++)
- **Real-time trading engine** with microsecond latency
- **Order Management System (OMS)**
- **Risk management** and position controls
- **Broker integration** (Kite Connect API)
- **Strategy execution** from AI-generated configs

## 🔗 Integration Workflow

1. **Natural Language Input** → Central MCP Server
2. **Intent Recognition** → Route to appropriate services
3. **AI Analysis** → Sentiment analysis + signal generation
4. **Market Data** → Stock discovery + screening
5. **Strategy Generation** → HFT configuration output
6. **Execution** → C++ trading engine deployment

## 📚 API Documentation

| Service | URL | Documentation |
|---------|-----|---------------|
| Central MCP | http://localhost:8000 | `/docs` |
| AI Analyzer | http://localhost:8001 | `/docs` |
| Stock Discovery | http://localhost:8002 | `/docs` |

## 🛠️ Development

### Project Structure
```
algo-bot/
├── ai-bot/                     # News analysis & AI service
│   ├── src/                    # Core implementation
│   ├── api_server.py          # FastAPI server
│   └── start_api.py           # Startup script
├── stock-discovery-service/    # Stock data service
│   ├── src/                    # Core implementation
│   ├── api_server.py          # FastAPI server
│   └── start_api.py           # Startup script
├── central-mcp-server/         # Orchestration service
│   ├── mcp_server.py          # MCP server
│   └── start_mcp.py           # Startup script
├── hftbot/                     # C++ trading engine
│   └── src/                    # C++ implementation
└── start_all_services.py       # Master startup script
```

### Adding New Services

1. Create service directory with `api_server.py` and `start_api.py`
2. Add service configuration to `central-mcp-server/mcp_server.py`
3. Update `start_all_services.py` with new service details

## 🔧 Configuration

Services are configured to run on:
- **Central MCP Server:** Port 8000
- **AI Analyzer Bot:** Port 8001
- **Stock Discovery Service:** Port 8002

Modify ports in respective `start_*.py` files as needed.

## 🚦 Monitoring

**Check System Health:**
```bash
curl http://localhost:8000/status
```

**Initialize All Services:**
```bash
curl -X POST http://localhost:8000/initialize-services
```

## 🎯 Example Use Cases

1. **Sentiment-Driven Trading:** "analyze TSLA news and generate trading signals"
2. **Market Discovery:** "find trending stocks in healthcare sector"
3. **Risk Assessment:** "screen technology stocks with low volatility"
4. **Strategy Generation:** "create HFT strategy for AAPL based on recent news"

## 🔒 Security Notes

- No authentication currently implemented (development environment)
- API keys and credentials should be properly secured in production
- Services run on localhost by default

## 📄 License

This project is for educational and research purposes.