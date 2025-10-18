# Web UI API Integration Fix

## Problem Summary

The web UI was trying to connect to **port 8000** (MCP server) and old service endpoints that don't exist in the current microservices architecture.

### Root Causes

1. **Outdated API Configuration** (`web-ui/src/services/api.js`)
   - Pointing to old ports: 8000 (MCP), 8001 (AI), 8002 (Stock), 8003 (HFT)
   - Should point to: 8005 (Auth), 8002 (Market Data), 8006 (Orders), 8007 (Risk), etc.

2. **Health Check Function**
   - `apiUtils.checkServicesHealth()` was calling non-existent MCP/AI/Stock services
   - Should check: Config, Auth, Market Data, Orders, Risk, Backtest, Notification, News, Strategy

3. **Initialize Services Button**
   - Trying to POST to `http://localhost:8000/initialize-services` (doesn't exist)
   - Should check health endpoints of all microservices

## Changes Made

### 1. Updated Service Endpoints (`web-ui/src/services/api.js`)

```javascript
const SERVICES = {
  AUTH: 'http://localhost:8005',
  MARKET_DATA: 'http://localhost:8002',
  ORDER_MANAGEMENT: 'http://localhost:8006',
  RISK_MANAGEMENT: 'http://localhost:8007',
  BACKTEST: 'http://localhost:8008',
  NOTIFICATION: 'http://localhost:8009',
  CONFIG: 'http://localhost:8010',
  NEWS_ANALYSIS: 'http://localhost:8001',
  STRATEGY: 'http://localhost:5002',
  API_GATEWAY: 'http://localhost:8000',  // For future use
};
```

### 2. Created Axios Instances for Each Microservice

Added API clients for:
- `authApi` (port 8005)
- `marketDataApi` (port 8002)
- `orderApi` (port 8006)
- `riskApi` (port 8007)
- `backtestApi` (port 8008)
- `notificationApi` (port 8009)
- `configApi` (port 8010)
- `newsApi` (port 8001)
- `strategyApi` (port 5002)

### 3. Rewrote `checkServicesHealth()` Function

Now checks all 9 microservices via their `/health` endpoints:

```javascript
async checkServicesHealth() {
  // Check each microservice /health endpoint
  // Returns: { config: true, auth: true, ..., allHealthy: true, healthyCount: 9 }
}
```

### 4. Rewrote `initializeAllServices()` Function

Now pings each microservice's `/health` endpoint to verify connectivity:

```javascript
async initializeAllServices() {
  // Calls /health on all 9 microservices
  // Returns detailed status for each service
}
```

### 5. Updated App.jsx

- Changed service status indicators from "MCP Server", "AI Analyzer", "Stock Discovery"
- To: "Config Service", "Authentication", "Market Data", "Order Management", "Risk Management", "News Analysis", "Strategy Service"
- Added counter: "X/9 services healthy"

### 6. Updated Environment Variables (`.env`)

Added all microservice URLs:
```
VITE_AUTH_API_URL=http://localhost:8005
VITE_MARKET_DATA_URL=http://localhost:8002
VITE_ORDER_MANAGEMENT_URL=http://localhost:8006
VITE_RISK_MANAGEMENT_URL=http://localhost:8007
VITE_BACKTEST_URL=http://localhost:8008
VITE_NOTIFICATION_URL=http://localhost:8009
VITE_CONFIG_URL=http://localhost:8010
VITE_NEWS_ANALYSIS_URL=http://localhost:8001
VITE_STRATEGY_URL=http://localhost:5002
```

### 7. Updated Vite Config

Added `strictPort: true` to fail if port 3000 is unavailable (instead of silently using 3001).

## Current Architecture

### Direct Service Communication (Active)
```
Web UI (port 3000)
    ↓ Direct HTTP calls
    ├─→ Config Service (8010)
    ├─→ Auth Service (8005)
    ├─→ Market Data (8002)
    ├─→ Order Management (8006)
    ├─→ Risk Management (8007)
    ├─→ Backtest (8008)
    ├─→ Notification (8009)
    ├─→ News Analysis (8001)
    └─→ Strategy (5002)
```

### API Gateway (Available but NOT Running)

The Nginx API gateway is configured in `services/api-gateway/nginx.conf` but not currently running.

**When enabled**, it would provide:
- Single entry point on port 80
- Rate limiting
- Centralized CORS
- Load balancing (for future multi-instance deployments)
- Routing: `/api/auth/*` → 8005, `/api/market/*` → 8002, etc.

## Testing

### Check Service Status
```bash
python3 check_services.py
```

### Test Health Endpoints
```bash
python3 test_services.py
```

### Start All Services
```bash
python3 start_microservices.py
```

### Restart Everything Cleanly
```bash
./restart_all.sh
```

## What Was Wrong with Port 8000?

Port 8000 was the **MCP (Master Control Program) server** from an older architecture that:
- Acted as a central coordinator
- Had an `/initialize-services` endpoint
- Managed AI analyzer and stock discovery services

**This architecture was replaced** with independent microservices that:
- Run on their own ports (8001-8010, 5002)
- Each has its own `/health` endpoint
- Don't require a central initialization service

## Why "Initialize Services" Now Works

The button now:
1. Pings each microservice's `/health` endpoint
2. Shows connection status for all 9 services
3. Doesn't require a centralized initialization endpoint
4. Works with the actual running microservices

## Result

✅ Web UI now correctly connects to all 9 microservices
✅ Health checks work properly
✅ "Initialize Services" button validates all service connections
✅ Service status indicators show real microservice health
✅ No more failed connections to port 8000

## Next Steps (Optional)

1. **Enable API Gateway**: Start Nginx gateway on port 80/8000 for production
2. **Update Web UI**: Change API calls to use gateway routes (`/api/auth/*`, etc.)
3. **Add Load Balancing**: Configure multiple instances per service in nginx.conf
