# Options Trading Implementation - Intraday Trading

## 🎯 Overview

Complete options trading infrastructure for intraday algorithmic trading with support for Indian markets (NSE) and international markets.

---

## ✅ Phase 1: Core Infrastructure (COMPLETED)

### 1. Options Data Models (C++)

**File**: `/hftbot/include/broker/options_types.hpp`

#### Key Components:

- **InstrumentType enum**: `EQUITY`, `OPTION_CALL`, `OPTION_PUT`, `FUTURE`
- **OptionType enum**: `CALL`, `PUT`
- **Greeks struct**: Delta, Gamma, Theta, Vega, Rho
- **OptionContract struct**:
  - Symbol, underlying, strike, expiry
  - Market data (price, bid/ask, volume, OI)
  - Greeks and IV
  - Helper methods: `is_itm()`, `is_atm()`, `is_otm()`, `intrinsic_value()`, `time_value()`

- **OptionChain struct**:
  - Calls and puts arrays
  - PCR (Put-Call Ratio) metrics
  - ATM strike calculation
  - Get option by strike helper

- **OptionStrategy struct**:
  - Multi-leg strategies
  - Entry/exit times for intraday
  - Risk parameters (max loss, target profit)
  - Portfolio Greeks calculation
  - Payoff calculation at expiry

---

### 2. Options Database (SQLite)

**Files**:
- Schema: `/stock-discovery-service/database/options_schema.sql`
- Helper: `/stock-discovery-service/database/options_db_helper.py`

#### Tables:

1. **option_contracts**: Store all option contracts with Greeks
2. **option_chains**: Chain metadata (PCR, max pain, ATM strike)
3. **options_ticks**: Intraday tick data for HFT
4. **option_expiries**: Track available expiries (weekly/monthly/quarterly)
5. **option_strategies**: Save user strategies

#### Views:

- `active_expiries`: Get active expiries with contract counts
- `atm_options`: Find ATM options by distance from underlying
- `high_oi_options`: Get high OI strikes for support/resistance

#### Key Functions:

```python
# Chain operations
get_option_chain(underlying, expiry_date)
get_atm_options(underlying, expiry_date, underlying_price)
search_options(filters)

# Expiries
get_active_expiries(underlying)
get_nearest_expiry(underlying, expiry_type)

# Analysis
calculate_and_update_pcr(underlying, expiry_date)
calculate_max_pain(underlying, expiry_date)
get_high_oi_strikes(underlying, expiry_date)

# Strategies
save_strategy(strategy_data)
get_strategies(underlying, strategy_type)
```

---

### 3. Options Discovery API

**File**: `/stock-discovery-service/options_api.py`

#### Endpoints (Port 8004):

##### Health & Status
- `GET /health` - Health check
- `GET /status` - Service status

##### Option Chain
- `POST /options/chain` - Get complete option chain
- `POST /options/search` - Search options with filters
- `POST /options/atm` - Get ATM call/put
- `POST /options/add` - Add option contract
- `POST /options/bulk-add` - Bulk add contracts

##### Expiries
- `POST /options/expiries` - Get active expiries
- `GET /options/expiries/nearest/{underlying}` - Get nearest expiry

##### Analysis
- `POST /options/pcr` - Calculate PCR
- `POST /options/max-pain` - Calculate max pain strike
- `POST /options/high-oi` - Get high OI strikes

##### Strategies
- `POST /strategies/save` - Save strategy
- `GET /strategies/list` - List saved strategies

---

### 4. Data Providers

**File**: `/stock-discovery-service/providers/nse_options_provider.py`

#### NSE Options Provider:

- Fetches live option chains from NSE India
- Supports: NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY
- Auto-caches to database
- Calculates PCR, ATM strike

#### Mock Options Provider:

- Generates realistic mock option chains
- Used for testing and backtesting
- Pre-populated with NIFTY and BANKNIFTY data

---

### 5. Black-Scholes Pricing Model

**File**: `/hftbot/include/pricing/black_scholes.hpp`

#### Functions:

```cpp
// Pricing
double call_price(S, K, r, sigma, T)
double put_price(S, K, r, sigma, T)

// Greeks
double delta(S, K, r, sigma, T, is_call)
double gamma(S, K, r, sigma, T)
double theta(S, K, r, sigma, T, is_call)  // Per day
double vega(S, K, r, sigma, T)
double rho(S, K, r, sigma, T, is_call)

// Implied Volatility
double implied_volatility(market_price, S, K, r, T, is_call)

// All Greeks at once
Greeks calculate_greeks(S, K, r, sigma, T, is_call)
```

---

## 🚀 How to Use

### 1. Start Options API Server

```bash
cd stock-discovery-service
python3 options_api.py
```

Server runs on: `http://localhost:8004`

### 2. Populate Options Data

```python
# Using Mock Provider
from providers.nse_options_provider import MockOptionsProvider

mock = MockOptionsProvider()
mock.fetch_and_store_chain('NIFTY')
mock.fetch_and_store_chain('BANKNIFTY')
```

### 3. Fetch Option Chain

```bash
curl -X POST http://localhost:8004/options/chain \
  -H "Content-Type: application/json" \
  -d '{"underlying": "NIFTY", "expiry_date": "2025-10-09"}'
```

### 4. Get ATM Options

```bash
curl -X POST http://localhost:8004/options/atm \
  -H "Content-Type: application/json" \
  -d '{
    "underlying": "NIFTY",
    "expiry_date": "2025-10-09",
    "underlying_price": 21500
  }'
```

### 5. Calculate PCR

```bash
curl -X POST http://localhost:8004/options/pcr \
  -H "Content-Type: application/json" \
  -d '{"underlying": "NIFTY", "expiry_date": "2025-10-09"}'
```

---

## 📊 Example: Options Strategy

### Intraday Straddle Strategy (YAML)

```yaml
strategy:
  name: "nifty_intraday_straddle"
  type: "options"

  settings:
    underlying: "NIFTY"
    expiry_type: "weekly"
    entry_time: "09:30"
    exit_time: "15:15"
    capital: 100000
    max_loss: 10000
    target_profit: 15000

  strategy_type: "straddle"

  legs:
    - action: "BUY"
      option_type: "CE"
      strike_selection: "atm"
      quantity: 2

    - action: "BUY"
      option_type: "PE"
      strike_selection: "atm"
      quantity: 2

  entry_conditions:
    - indicator: nifty_iv
      op: '>'
      value: 15

  exit_conditions:
    - indicator: pnl
      op: '>='
      value: 15000
    - indicator: pnl
      op: '<='
      value: -10000
    - indicator: time
      op: '>='
      value: '15:15'
```

---

## 📈 Database Stats

```bash
# Check options database
sqlite3 database/options.db

# View contract count
SELECT underlying, COUNT(*) as contracts
FROM option_contracts
GROUP BY underlying;

# NIFTY:      62 contracts (31 calls + 31 puts)
# BANKNIFTY:  62 contracts (31 calls + 31 puts)

# View active expiries
SELECT * FROM option_expiries;

# Check PCR
SELECT underlying, expiry_date, pcr_oi, pcr_volume
FROM option_chains;
```

---

## 🔧 Testing Black-Scholes

```cpp
#include "pricing/black_scholes.hpp"

using namespace hftbot::pricing;

// Calculate call option price
double S = 21500;      // NIFTY spot
double K = 21500;      // ATM strike
double r = 0.06;       // 6% risk-free rate
double sigma = 0.15;   // 15% IV
double T = 7.0/365.0;  // 7 days to expiry

double price = BlackScholes::call_price(S, K, r, sigma, T);
// Result: ~100.0

// Calculate all Greeks
auto greeks = BlackScholes::calculate_greeks(S, K, r, sigma, T, true);
// Delta: ~0.5 (ATM)
// Gamma: ~0.001
// Theta: ~-5.0 (per day)
// Vega: ~15.0
// Rho: ~2.5
```

---

## 🎯 Next Steps (TODO)

### Phase 2: Indicators & Strategies (Pending)

1. **Options Indicators**:
   - [ ] PCR-based signals
   - [ ] Max Pain analysis
   - [ ] OI buildup/unwinding detection
   - [ ] IV percentile tracking

2. **Strategy Templates**:
   - [ ] Straddle
   - [ ] Strangle
   - [ ] Iron Condor
   - [ ] Bull/Bear spreads
   - [ ] Butterfly

### Phase 3: UI Components (Pending)

1. **OptionsSearch Component** (React):
   - Search by underlying
   - Display Greeks, IV, OI
   - Filter by moneyness

2. **OptionsChain Viewer**:
   - Interactive chain table
   - Calls on left, puts on right
   - Color-coded by moneyness
   - Click to build strategies

3. **Payoff Diagram**:
   - Multi-leg strategy visualization
   - Break-even points
   - Max profit/loss display

### Phase 4: Backtesting (Pending)

1. **Intraday Options Backtesting**:
   - [ ] Force square-off at 3:15 PM
   - [ ] Account for theta decay
   - [ ] Simulate IV changes
   - [ ] Bid-ask spread modeling

2. **Risk Management**:
   - [ ] Portfolio Greeks limits
   - [ ] Max contracts per strategy
   - [ ] Margin requirements

---

## 🎉 Current Status

### ✅ Completed:
1. ✅ Options data models (C++)
2. ✅ Options database schema
3. ✅ Options API endpoints
4. ✅ NSE/Mock data providers
5. ✅ Black-Scholes pricing model

### 🚧 In Progress:
- Options indicators
- Strategy templates
- UI components

### 📋 Pending:
- Intraday backtesting
- Risk management
- Payoff diagrams

---

## 📞 API Quick Reference

### Base URL: `http://localhost:8004`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/options/chain` | Get option chain |
| POST | `/options/atm` | Get ATM options |
| POST | `/options/pcr` | Calculate PCR |
| POST | `/options/max-pain` | Get max pain |
| POST | `/options/high-oi` | High OI strikes |
| POST | `/strategies/save` | Save strategy |
| GET | `/strategies/list` | List strategies |

---

## 🛠️ Tech Stack

- **Backend**: Python (FastAPI), C++ (HFT Core)
- **Database**: SQLite
- **Pricing**: Black-Scholes model
- **Data**: NSE APIs, yfinance
- **Frontend**: React (pending)

---

## 📝 Notes

- All times in IST for Indian markets
- Intraday strategies auto square-off at 3:15 PM
- Greeks calculated using Black-Scholes
- PCR > 1.0 = Bullish, PCR < 1.0 = Bearish
- Max pain shows likely expiry level

---

**Status**: Phase 1 Complete ✅
**Next**: Build UI components and strategy templates
