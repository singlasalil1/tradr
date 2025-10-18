# 📁 Project Directory Structure Analysis

## Overview
This document provides a comprehensive analysis of the algo-bot project structure, identifying useful and potentially redundant files.

---

## 🏗️ Project Architecture

The project consists of **3 main architectural layers**:

1. **Microservices Layer** (`/services`) - New, actively used
2. **Legacy Services Layer** (`/ai-bot`, `/stock-discovery-service`, `/central-mcp-server`) - Older services, partially replaced
3. **Core C++ Trading Engine** (`/hftbot`) - High-frequency trading engine
4. **Web UI** (`/web-ui`) - React frontend application
5. **Strategy Management** (`/strategy-service`) - Strategy CRUD operations

---

## 📊 Directory Structure with Status

### ✅ **ACTIVELY USED - CRITICAL**

#### 1. `/web-ui` - React Frontend Application
**Status**: ✅ **ACTIVELY USED & CRITICAL**
- **Purpose**: Main user interface for the trading platform
- **Technology**: React, Vite, TailwindCSS
- **Port**: 3000 (dev), served via Node/Vite

**Key Files**:
- `src/pages/` - All page components
  - `Dashboard.jsx` - Main dashboard
  - `Strategies.jsx` - Equity strategy management ✅
  - `OptionsTrading.jsx` - Options strategy management ✅
  - `Backtest.jsx` - Backtesting interface ✅
  - `StockAnalysis.jsx` - Stock sentiment analysis
  - `AIAssistant.jsx` - AI chat interface
- `src/components/` - Reusable components
  - `StrategyBuilder.jsx` - Equity strategy builder ✅
  - `options/OptionsStrategyBuilder.jsx` - Options strategy builder ✅
  - `layout/` - Layout components (Header, Sidebar, etc.)
- `src/services/` - API integration
  - `api.js` - All API endpoints ✅
  - `strategyService.js` - Strategy CRUD operations ✅
  - `indicatorService.js` - Indicator fetching ✅
  - `authService.js` - Authentication
- `package.json` - Dependencies
- `vite.config.js` - Build configuration

**Verdict**: ✅ **KEEP - ACTIVELY DEVELOPED**

---

#### 2. `/strategy-service` - Strategy Management Service
**Status**: ✅ **ACTIVELY USED & CRITICAL**
- **Purpose**: CRUD operations for trading strategies (both equity & options)
- **Technology**: Python Flask
- **Port**: 5002

**Key Files**:
- `api_server.py` - Main Flask API server ✅
- `utils/file_manager.py` - Strategy file operations ✅
- `utils/yaml_generator.py` - YAML generation ✅
- `utils/indicator_registry.py` - Indicator metadata ✅
- `indicators_registry.yaml` - Indicator definitions ✅
- `strategies/options/` - Saved options strategies ✅
- `strategies/equity/` - Saved equity strategies ✅
- `requirements.txt` - Python dependencies

**Verdict**: ✅ **KEEP - ACTIVELY USED**

---

#### 3. `/services/market-data-service` - Market Data API
**Status**: ✅ **ACTIVELY USED & CRITICAL**
- **Purpose**: Stock search, market data, trending stocks
- **Technology**: Python FastAPI, YFinance
- **Port**: 8002

**Key Files**:
- `app.py` - FastAPI server with yfinance integration ✅
- `requirements.txt` - Dependencies (includes yfinance) ✅
- `start_service.sh` - Startup script

**API Endpoints**:
- `POST /search` - Stock search ✅
- `GET /market-data/{symbol}` - Market data ✅
- `GET /trending` - Trending stocks ✅

**Verdict**: ✅ **KEEP - ACTIVELY USED**

---

#### 4. `/ai-bot` - AI News Analysis Service
**Status**: ✅ **ACTIVELY USED & CRITICAL**
- **Purpose**: News sentiment analysis using FinBERT
- **Technology**: Python FastAPI, FinBERT
- **Port**: 8001

**Key Files**:
- `api_server.py` - FastAPI server ✅
- `src/core/analyzer.py` - Core analysis engine ✅
- `src/analysis/finbert_sentiment.py` - FinBERT integration ✅
- `src/news_sources/yahoo_finance.py` - News fetching ✅
- `src/news_sources/google_news.py` - News fetching ✅
- `requirements.txt` - Dependencies ✅

**API Endpoints**:
- `POST /initialize` - Initialize analyzer ✅
- `POST /analyze` - Analyze stock news ✅

**Verdict**: ✅ **KEEP - ACTIVELY USED**

---

#### 5. `/hftbot` - C++ High-Frequency Trading Engine
**Status**: ✅ **ACTIVELY USED - CORE TRADING ENGINE**
- **Purpose**: Real-time trading execution, backtesting
- **Technology**: C++, CMake
- **Binaries**: `build/hftbot`, `build/hftbot_server`

**Key Directories**:
- `src/` - C++ source code
  - `main.cpp` - Main trading bot entry ✅
  - `http_server.cpp` - HTTP server for external control ✅
  - `strategies/` - Strategy execution engine ✅
  - `indicators/` - Technical indicators ✅
  - `broker/` - Broker integration (Kite Connect) ✅
- `include/` - Header files ✅
- `config/` - Configuration files
  - `hftbot_config.yaml` - Main config ✅
  - `strategies/` - Strategy configurations ✅
- `build/` - Compiled binaries ✅
- `CMakeLists.txt` - Build configuration ✅

**Verdict**: ✅ **KEEP - CORE TRADING ENGINE**

---

#### 6. `/services/` - Microservices (New Architecture)
**Status**: ✅ **ACTIVELY USED - MICROSERVICES**

These services represent the new microservices architecture:

##### a. `/services/auth-service` (Port 8005)
- **Purpose**: User authentication, Google OAuth, JWT sessions
- **Files**: `app.py`, `database/auth_db_helper.py`
- **Verdict**: ✅ **KEEP**

##### b. `/services/backtest-service` (Port 8008)
- **Purpose**: Strategy backtesting (may overlap with hftbot)
- **Files**: `app.py`
- **Status**: 🟡 **POSSIBLY REDUNDANT** - hftbot has backtesting
- **Verdict**: 🔍 **REVIEW** - May be replaced by hftbot backtesting

##### c. `/services/order-management-service` (Port 8006)
- **Purpose**: Order creation, tracking, execution
- **Files**: `app.py`
- **Verdict**: ✅ **KEEP** - Important for order management

##### d. `/services/risk-management-service` (Port 8007)
- **Purpose**: Risk calculation, position sizing
- **Files**: `app.py`
- **Verdict**: ✅ **KEEP** - Critical for risk management

##### e. `/services/notification-service` (Port 8009)
- **Purpose**: Alerts and notifications
- **Files**: `app.py`
- **Verdict**: ✅ **KEEP** - Useful for alerts

##### f. `/services/config-service` (Port 8010)
- **Purpose**: Centralized configuration management
- **Files**: `app.py`
- **Verdict**: 🟡 **OPTIONAL** - Nice to have

##### g. `/services/api-gateway`
- **Purpose**: Nginx-based API gateway
- **Status**: ❌ **NOT IMPLEMENTED** - Only README exists
- **Verdict**: 🗑️ **REMOVE or IMPLEMENT**

---

### 🟡 **LEGACY / PARTIALLY USED**

#### 7. `/stock-discovery-service` - Legacy Stock Discovery
**Status**: 🟡 **LEGACY - REPLACED BY market-data-service**
- **Purpose**: Stock discovery, screening, options data
- **Port**: Originally 8002 (now used by new market-data-service)
- **Overlap**:
  - Stock search → Now in `/services/market-data-service`
  - Market data → Now in `/services/market-data-service`

**Key Files**:
- `api_server.py` - Main API (OLD)
- `src/services/stock_discovery_service.py` - Core logic
- `src/services/yfinance_provider.py` - YFinance integration
- `providers/nse_options_provider.py` - NSE options (India-specific)
- `database/` - Database helpers (auth, options)
- `fibonacci_service.py` - Fibonacci levels

**Useful Parts**:
- 🟢 `providers/nse_options_provider.py` - NSE options (not in new service)
- 🟢 `fibonacci_service.py` - Fibonacci calculations
- 🟢 `database/options_db_helper.py` - Options database

**Redundant Parts**:
- 🔴 `src/services/yfinance_provider.py` - Replaced by market-data-service
- 🔴 `src/services/stock_discovery_service.py` - Replaced

**Verdict**: 🔍 **REVIEW & MIGRATE**
- Migrate NSE options and Fibonacci to new services
- Then deprecate

---

#### 8. `/central-mcp-server` - MCP Orchestration Server
**Status**: 🟡 **LEGACY - QUESTIONABLE USE**
- **Purpose**: Natural language interface, service orchestration
- **Port**: 8000 (conflicts with API Gateway)
- **Technology**: Python FastAPI

**Files**:
- `mcp_server.py` - Main orchestration server
- `start_mcp.py` - Startup script

**Issues**:
- Port 8000 conflicts with planned API Gateway
- Functionality overlaps with web-ui
- NLP interface not actively used

**Verdict**: 🗑️ **CONSIDER REMOVING** or change port

---

### 🗑️ **USELESS / REDUNDANT FILES**

#### 9. Documentation Files (Root Level)
**Status**: 📄 **DOCUMENTATION - REVIEW & CONSOLIDATE**

Many documentation files at root level:

**Useful Documentation**:
- ✅ `README.md` - Main project README
- ✅ `MICROSERVICES_ARCHITECTURE.md` - Architecture docs
- ✅ `QUICK_START_MICROSERVICES.md` - Startup guide

**Redundant/Outdated Documentation**:
- 🟡 `AUTHENTICATION_IMPLEMENTATION.md` - Auth docs (may be outdated)
- 🟡 `COMPLETE_IMPLEMENTATION_SUMMARY.md` - Implementation notes
- 🟡 `CPP_BACKTEST_INVESTIGATION.md` - Investigation notes
- 🟡 `ENHANCED_MCP_INTEGRATION.md` - MCP notes (if MCP removed)
- 🟡 `OPTIONS_TRADING_IMPLEMENTATION.md` - Implementation notes
- 🟡 `QUICK_START_GUIDE.md` - Older guide
- 🟡 `README_AUTH.md` - Duplicate auth docs
- 🟡 `WEB_UI_FIX_SUMMARY.md` - Temporary fix notes
- 🟡 `Flow Diagram.png` - May be outdated

**Verdict**: 🗑️ **CONSOLIDATE** - Merge into main README or delete

---

#### 10. Test/Utility Scripts (Root Level)
**Status**: 🔧 **UTILITIES - SOME USEFUL**

**Useful Scripts**:
- ✅ `start_all_services.py` - Start all services
- ✅ `start_microservices.py` - Start microservices
- ✅ `restart_all.sh` - Restart services
- ✅ `check_services.py` - Health check script

**Potentially Useless Scripts**:
- 🗑️ `test_mcp_integration.py` - If MCP removed
- 🗑️ `test_services.py` - Basic tests

**Verdict**: ✅ **KEEP USEFUL SCRIPTS**, remove MCP-related ones

---

#### 11. Build Artifacts & Cache Files
**Status**: 🗑️ **TEMPORARY - SHOULD BE IN .gitignore**

**Files to Remove from Git**:
- `.DS_Store` - macOS system file
- `ai-bot/.DS_Store` - macOS system file
- `hftbot/build/` - Compiled binaries (should be in .gitignore)
- `web-ui/dist/` - Build output (should be in .gitignore)
- `__pycache__/` directories - Python cache

**Verdict**: 🗑️ **ADD TO .gitignore & REMOVE FROM GIT**

---

#### 12. Strategy Files (Test Data)
**Status**: 🟡 **TEST DATA - REVIEW**

**Locations**:
- `hftbot/config/strategies/options/` - Many test strategies
- `hftbot/config/strategies/equity/` - Test strategies
- `strategy-service/strategies/options/` - Saved strategies
- `strategy-service/strategies/equity/` - Saved strategies

**Test Strategies** (Can be deleted):
- `untitled_strategy_*.json` - Multiple untitled strategies
- `test_1_*.json` - Test strategies
- `gjvjvj_*.json` - Random test names
- `hjhv_*.json` - Random test names

**Verdict**: 🗑️ **DELETE TEST STRATEGIES** - Keep only examples

---

#### 13. Duplicate Config Files
**Status**: 🟡 **DUPLICATES - CONSOLIDATE**

Multiple config files in hftbot:
- `config/hftbot_config.yaml` - Main config ✅
- `config/strategy_config.yaml` - Strategy config
- `config/strategy_config_with_broker.yaml` - With broker
- `config/ai_generated_*.yaml` - AI-generated configs

**Verdict**: 🔍 **REVIEW & CONSOLIDATE**

---

## 📋 Summary: What to Keep vs Delete

### ✅ **KEEP (Critical & Active)**

1. **`/web-ui`** - React frontend (CRITICAL)
2. **`/strategy-service`** - Strategy CRUD service (CRITICAL)
3. **`/services/market-data-service`** - Market data API (CRITICAL)
4. **`/ai-bot`** - News analysis service (CRITICAL)
5. **`/hftbot`** - C++ trading engine (CRITICAL)
6. **`/services/auth-service`** - Authentication
7. **`/services/order-management-service`** - Order management
8. **`/services/risk-management-service`** - Risk management
9. **`/services/notification-service`** - Notifications
10. **`/shared`** - Shared utilities
11. **`start_all_services.py`** - Service launcher
12. **`start_microservices.py`** - Microservice launcher
13. **`check_services.py`** - Health checker
14. **`restart_all.sh`** - Restart script

---

### 🟡 **REVIEW & MIGRATE**

1. **`/stock-discovery-service`**
   - Migrate: NSE options, Fibonacci service
   - Delete: Redundant stock search/discovery

2. **`/services/backtest-service`**
   - Review: May overlap with hftbot backtesting
   - Decision: Keep if Python backtesting needed

3. **`/services/config-service`**
   - Optional: Nice to have but not critical

4. **Root documentation files**
   - Consolidate into main README or Wiki

---

### 🗑️ **DELETE / DEPRECATE**

1. **`/central-mcp-server`** - Port conflict, redundant
2. **`/services/api-gateway`** - Not implemented (just README)
3. **Build artifacts**:
   - `.DS_Store` files
   - `hftbot/build/` (should be gitignored)
   - `web-ui/dist/` (should be gitignored)
4. **Test strategies**:
   - `untitled_strategy_*.json`
   - `test_1_*.json`
   - Random test names
5. **Temporary documentation**:
   - `WEB_UI_FIX_SUMMARY.md`
   - `COMPLETE_IMPLEMENTATION_SUMMARY.md`
   - `CPP_BACKTEST_INVESTIGATION.md`
6. **Test scripts** (if MCP removed):
   - `test_mcp_integration.py`

---

## 🎯 Recommended Actions

### Priority 1: Cleanup Build Artifacts
```bash
# Add to .gitignore
echo "*.DS_Store" >> .gitignore
echo "hftbot/build/" >> .gitignore
echo "web-ui/dist/" >> .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore

# Remove from git
git rm --cached .DS_Store ai-bot/.DS_Store
git rm -r --cached hftbot/build/
git rm -r --cached web-ui/dist/
```

### Priority 2: Delete Test Strategies
```bash
cd hftbot/config/strategies/options/
rm untitled_strategy_*.json untitled_strategy_*.yaml
rm test_1_*.json test_1_*.yaml
rm gjvjvj_*.json gjvjvj_*.yaml
rm hjhv_*.json hjhv_*.yaml

cd ../../../../strategy-service/strategies/options/
# Same cleanup
```

### Priority 3: Consolidate Documentation
```bash
# Create docs/ folder
mkdir docs/
mv AUTHENTICATION_IMPLEMENTATION.md docs/
mv COMPLETE_IMPLEMENTATION_SUMMARY.md docs/
mv CPP_BACKTEST_INVESTIGATION.md docs/
mv ENHANCED_MCP_INTEGRATION.md docs/
mv OPTIONS_TRADING_IMPLEMENTATION.md docs/
mv WEB_UI_FIX_SUMMARY.md docs/
mv "Flow Diagram.png" docs/

# Delete redundant
rm README_AUTH.md
rm QUICK_START_GUIDE.md
```

### Priority 4: Migrate from stock-discovery-service
```bash
# Extract useful code:
# 1. NSE options provider → new microservice or market-data-service
# 2. Fibonacci service → market-data-service
# 3. Options database → separate options-service

# Then deprecate stock-discovery-service
```

### Priority 5: Remove/Fix central-mcp-server
```bash
# Option A: Change port
# Edit central-mcp-server/start_mcp.py to use port 8080

# Option B: Remove if not needed
rm -rf central-mcp-server/
rm test_mcp_integration.py
```

---

## 📊 Final Statistics

| Category | Count | Status |
|----------|-------|--------|
| **Active Services** | 9 | ✅ Keep |
| **Legacy Services** | 2 | 🟡 Review |
| **Redundant Docs** | 8 | 🗑️ Consolidate |
| **Test Files** | 15+ | 🗑️ Delete |
| **Build Artifacts** | Many | 🗑️ Gitignore |

---

## 🔮 Future Architecture Recommendation

**Ideal Structure**:
```
algo-bot/
├── services/                  # All microservices
│   ├── market-data-service/   # Market data (current)
│   ├── auth-service/          # Authentication
│   ├── strategy-service/      # Strategy CRUD (move from root)
│   ├── ai-analysis-service/   # News analysis (move from ai-bot)
│   ├── order-service/         # Order management
│   ├── risk-service/          # Risk management
│   ├── notification-service/  # Notifications
│   └── options-service/       # Options-specific (NEW)
├── hftbot/                    # C++ trading engine
├── web-ui/                    # React frontend
├── shared/                    # Shared libraries
├── infrastructure/            # Docker, K8s configs
├── docs/                      # All documentation (NEW)
├── scripts/                   # Utility scripts (NEW)
└── README.md                  # Main README
```

**Benefits**:
- All services in `/services`
- Clean root directory
- Organized documentation
- Easier deployment
- Better maintainability

---

**Last Updated**: 2025-10-15
**Status**: ✅ Analysis Complete
