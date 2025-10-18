# C++ HFT Bot Backtest Investigation Report

**Date**: 2025-10-01
**Status**: ✅ Investigation Complete

---

## 🎯 Objective

Determine if the C++ HFT bot can be used for backtesting strategies instead of Python, and how to integrate it with the web UI for batch strategy analysis.

---

## 📊 Findings

### ✅ **Backtest Capability EXISTS**

The C++ HFT bot has a **BacktestBroker** class that implements backtesting functionality.

**Location**: `/hftbot/include/broker/broker_config.hpp:106`

```cpp
class BacktestBroker : public IBroker {
public:
    BacktestBroker(const BrokerConfig& config);

    // Key methods:
    HistoricalData get_historical_data(...);
    OrderResponse place_order(const OrderRequest& order);
    void set_current_time(const time_point& time);
    void set_current_price(const string& symbol, double price);

private:
    std::map<std::string, double> current_prices_;
    std::map<std::string, OrderResponse> orders_;
};
```

### 📁 **Configuration System**

#### YAML-Based Strategy Configuration

**Example**: `/hftbot/config/ai_generated_aapl_strategy.yaml`

```yaml
name: EMA Crossover Strategy

broker:
  type: paper              # or "backtest"
  trading_mode: paper
  initial_capital: 100000.0
  max_daily_loss: 5000.0

settings:
  max_open_positions: 6
  risk_per_trade: 0.02
  default_quantity: 120

indicators:
  fast_ema:
    type: EMA
    numeric_params:
      period: 9
    price_source: CLOSE
  slow_ema:
    type: EMA
    numeric_params:
      period: 21
    price_source: CLOSE

entry_rule:
  condition:
    operator: '>'
    left: fast_ema
    right: slow_ema

exit_rule:
  condition:
    operator: '<'
    left: fast_ema
    right: slow_ema

instruments:
  - symbol: AAPL
    exchange: NSE
    quantity: 10
```

### 🏗️ **Current Bot Structure**

#### Entry Points

1. **main.cpp** - Simple demo with mock data feed
2. **main_with_broker.cpp** - Broker-integrated version (loads YAML config)
3. **main_broker_test.cpp** - Test harness for broker functionality

#### Broker Types Supported

```cpp
enum class BrokerType {
    PAPER,      // Paper trading (simulated)
    BACKTEST,   // Historical backtesting
    KITE,       // Zerodha Kite (live trading)
    LIVE        // Generic live trading
};
```

#### Current Build

- ✅ Executable exists: `/hftbot/build/hftbot`
- ⚠️ Current binary uses `main_broker_test.cpp` (simple test mode)
- 📝 Needs rebuild to use strategy config loader

---

## 🚧 Current Limitations

### 1. **No Historical Data Integration**

The BacktestBroker has a `get_historical_data()` method, but:
- No implementation found for fetching real market data
- Would need integration with yfinance or similar
- Currently relies on mock data feed

### 2. **No Standalone Backtest Mode**

Current usage:
```bash
# Does NOT work:
./hftbot config/strategy.yaml

# Current binary expects broker type as argument:
./hftbot paper  # or backtest, kite, etc.
```

### 3. **No Results Export**

- Backtest results are logged to console
- No JSON/CSV export mechanism
- No structured output for API consumption

### 4. **No Multi-Strategy Support**

- Designed to run one strategy at a time
- No batch processing built-in
- Would need wrapper script

---

## 💡 Proposed Architecture

### **Hybrid Approach: Python Orchestrator + C++ Engine**

```
┌─────────────────────────────────────────────────┐
│           Web UI (React)                        │
│  - Batch strategy selection                     │
│  - Results comparison table                     │
└─────────────────┬───────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────┐
│      Python API (FastAPI)                       │
│  /batch-backtest endpoint                       │
│                                                  │
│  FOR EACH (symbol, strategy) combination:       │
│                                                  │
│  Option A: Use Python Engine (yfinance)         │
│  ├─ Fast to implement ✅                        │
│  ├─ Already working ✅                          │
│  └─ Different from prod C++ ⚠️                  │
│                                                  │
│  Option B: Use C++ Engine (HFT Bot)             │
│  ├─ Generate YAML config                        │
│  ├─ Fetch historical data (yfinance)            │
│  ├─ Feed data to BacktestBroker                 │
│  ├─ Call C++ via subprocess                     │
│  ├─ Parse console logs                          │
│  └─ Extract results                             │
│                                                  │
└─────────────────┬───────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────┐
│      Results Aggregator                         │
│  - Rank by trades, returns, sharpe              │
│  - Generate comparison matrix                   │
│  - Return to web UI                             │
└─────────────────────────────────────────────────┘
```

---

## 🎯 Recommended Implementation Path

### **Phase 1: Use Python Backtest Engine** (Current) ⏰ Already Done

**Advantages:**
- ✅ Already implemented and working
- ✅ Fast iteration (no C++ compilation)
- ✅ Direct historical data access (yfinance)
- ✅ Easy to modify and extend

**Disadvantages:**
- ⚠️ Different code from production C++
- ⚠️ Slower execution (but acceptable for backtesting)

**Decision**: Use Python for batch backtesting MVP

### **Phase 2: Add C++ Integration** (Future Enhancement)

Required work to use C++ engine:

#### 2.1 Modify C++ Bot

```cpp
// Add to main.cpp or create backtest_main.cpp

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "Usage: " << argv[0] << " <config.yaml>" << std::endl;
        return 1;
    }

    std::string config_file = argv[1];

    // Load strategy config
    auto strategy_config = StrategyConfig::loadFromFile(config_file);

    // Create backtest broker
    auto broker = std::make_shared<BacktestBroker>(strategy_config->broker);

    // Run backtest
    BacktestEngine engine(broker, strategy_config);
    auto results = engine.run();

    // Output JSON results
    std::cout << results.to_json() << std::endl;

    return 0;
}
```

#### 2.2 Create BacktestEngine Class

```cpp
class BacktestEngine {
public:
    BacktestEngine(shared_ptr<BacktestBroker> broker,
                   shared_ptr<StrategyConfig> config);

    BacktestResults run();

private:
    void load_historical_data();
    void execute_strategy();
    BacktestResults calculate_metrics();
};

struct BacktestResults {
    int total_trades;
    double total_return;
    double sharpe_ratio;
    double max_drawdown;
    vector<Trade> trades;

    string to_json() const;
};
```

#### 2.3 Python Bridge

```python
async def run_cpp_backtest(symbol, strategy_type, params):
    # Generate YAML config
    yaml_path = generate_strategy_yaml(symbol, strategy_type, params)

    # Run C++ binary
    cmd = f"./hftbot/build/hftbot {yaml_path}"
    process = await asyncio.create_subprocess_shell(
        cmd,
        stdout=asyncio.subprocess.PIPE
    )

    stdout, _ = await process.communicate()

    # Parse JSON output
    results = json.loads(stdout.decode())

    return results
```

---

## 🚀 Implementation Plan for Batch Testing

### **Current Status: Use Python Engine**

Since Python backtesting is already working, we'll use it for the batch testing feature:

### API Endpoint Design

```python
@app.post("/batch-backtest")
async def batch_backtest(request: BatchBacktestRequest):
    """
    Run multiple backtests and return comparative analysis
    """
    symbols = request.symbols  # ["AAPL", "TSLA", "NVDA"]
    strategies = request.strategies  # ["ema_crossover", "rsi_reversal"]

    results = []
    total = len(symbols) * len(strategies)
    completed = 0

    for symbol in symbols:
        for strategy in strategies:
            # Run Python backtest (existing code)
            result = await run_single_backtest(
                symbol=symbol,
                strategy_type=strategy,
                timeframe=request.timeframe,
                start_date=request.start_date,
                end_date=request.end_date,
                initial_capital=request.initial_capital,
                commission=request.commission
            )

            results.append({
                "symbol": symbol,
                "strategy": strategy,
                "trades": result.total_trades,
                "return": result.total_return,
                "sharpe": result.sharpe_ratio,
                "win_rate": result.win_rate,
                "max_drawdown": result.max_drawdown
            })

            completed += 1
            # Could add progress callback here

    # Rank results
    ranked = sorted(results, key=lambda x: x['return'], reverse=True)

    return {
        "success": True,
        "total_combinations": total,
        "results": ranked
    }
```

---

## 📋 Next Steps

### Immediate (Use Python):

1. ✅ Keep existing Python backtest engine
2. 🔲 Create `/batch-backtest` endpoint
3. 🔲 Add multi-select UI for symbols/strategies
4. 🔲 Build comparison table component
5. 🔲 Add progress indicator
6. 🔲 Implement results ranking

### Future (C++ Integration):

1. Create BacktestEngine class in C++
2. Add historical data integration
3. Implement JSON output format
4. Create Python subprocess bridge
5. Add toggle: Python vs C++ engine
6. Performance comparison testing

---

## ✅ Decision

**Use Python backtest engine for MVP batch testing feature**

Reasons:
- Already implemented and tested
- No C++ changes needed
- Faster development
- Good enough performance for 10-20 backtests
- Can add C++ later if needed

C++ integration becomes valuable when:
- Need 100+ backtests (performance matters)
- Want exact production parity
- Running optimization (thousands of combinations)

---

## 📊 Performance Estimates

### Python Engine:
- Single backtest: 3-5 seconds
- 10 combinations: ~40 seconds
- 20 combinations: ~80 seconds

### C++ Engine (estimated):
- Single backtest: 0.5-1 second
- 10 combinations: ~8 seconds
- 20 combinations: ~16 seconds

**Verdict**: Python is acceptable for MVP with <20 combinations

---

## 🎯 Conclusion

**Recommendation**: Implement batch backtesting with Python engine

1. Faster to build
2. Lower complexity
3. Already working
4. Good enough performance
5. Can upgrade to C++ later if needed

**C++ integration is feasible** but should be Phase 2 after MVP proves valuable.
