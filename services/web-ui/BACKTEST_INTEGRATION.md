# Backtest Integration

## Overview

The Backtest page is now fully integrated with your AI bot's backtesting engine, which uses real historical market data from Yahoo Finance to simulate strategy performance.

## How It Works

### Backend (AI Bot API)

**Endpoint**: `POST http://localhost:8001/backtest`

The backtest engine:
1. Fetches real historical OHLCV data from Yahoo Finance using `yfinance`
2. Calculates technical indicators based on strategy type:
   - **EMA Crossover**: 9-period and 21-period EMAs
   - **RSI Reversal**: 14-period RSI (oversold < 30, overbought > 70)
   - **MACD Momentum**: 12/26/9 MACD with signal line crossovers
3. Simulates trades based on entry/exit signals
4. Calculates comprehensive performance metrics

### Frontend (Web UI)

**Page**: `/backtest`

The UI provides:
- Strategy selection (EMA Crossover, RSI Reversal, MACD Momentum)
- Stock symbol input (auto-uppercase)
- Timeframe selector (5m, 15m, 1h, 1d)
- Date range picker
- Capital and commission settings
- Real-time backtest execution
- Detailed results display

## Using the Backtest Feature

### Step 1: Configure Backtest

1. Navigate to **Backtest** page
2. Select a **Strategy** (EMA Crossover, RSI Reversal, or MACD Momentum)
3. Enter **Stock Symbol** (e.g., AAPL, TSLA, MSFT)
4. Choose **Timeframe** (5m, 15m, 1h, or 1d)
5. Set **Start Date** and **End Date**
6. Adjust **Initial Capital** (default: $10,000)
7. Set **Commission** percentage (default: 0.1%)

### Step 2: Run Backtest

Click **"Run Backtest"** button. The system will:
- Download historical data from Yahoo Finance
- Apply the selected strategy
- Simulate all trades
- Calculate performance metrics

### Step 3: Review Results

The results panel displays:

#### Performance Metrics
- **Total Return**: Overall percentage gain/loss
- **Sharpe Ratio**: Risk-adjusted return (higher is better)
- **Max Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades

#### Trade Statistics
- **Total Trades**: Number of completed trades
- **Profit Factor**: Gross profit / gross loss ratio
- **Average Win**: Mean profit per winning trade
- **Average Loss**: Mean loss per losing trade
- **Final Portfolio Value**: Ending capital amount

#### Additional Data
- **Recent Trades**: Last 10 trades with entry/exit details
- **Equity Curve**: Portfolio value over time (100 data points)

## Strategy Details

### EMA Crossover
- **Buy Signal**: Fast EMA (9) crosses above Slow EMA (21)
- **Sell Signal**: Fast EMA crosses below Slow EMA
- **Best For**: Trending markets
- **Timeframes**: 1h, 1d recommended

### RSI Reversal
- **Buy Signal**: RSI drops below 30 (oversold)
- **Sell Signal**: RSI rises above 70 (overbought)
- **Best For**: Range-bound markets
- **Timeframes**: 15m, 1h recommended

### MACD Momentum
- **Buy Signal**: MACD line crosses above signal line
- **Sell Signal**: MACD line crosses below signal line
- **Best For**: Momentum trading
- **Timeframes**: 15m, 1h recommended

## API Request Example

```bash
curl -X POST http://localhost:8001/backtest \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "AAPL",
    "strategy_type": "ema_crossover",
    "timeframe": "1d",
    "start_date": "2024-01-01",
    "end_date": "2024-09-30",
    "initial_capital": 10000,
    "commission": 0.001
  }'
```

## API Response Structure

```json
{
  "success": true,
  "symbol": "AAPL",
  "strategy_type": "ema_crossover",
  "total_return": 23.17,
  "sharpe_ratio": 0.90,
  "max_drawdown": -15.94,
  "win_rate": 65.5,
  "total_trades": 42,
  "profit_factor": 2.15,
  "avg_win": 245.50,
  "avg_loss": -132.20,
  "final_value": 12317.08,
  "trades": [...],
  "equity_curve": [...],
  "timestamp": "2025-09-30T17:22:49.786825"
}
```

## Performance Considerations

### Data Fetching
- **Intraday data** (5m, 15m, 1h): Limited to last 60 days by Yahoo Finance
- **Daily data** (1d): Can fetch years of history
- First request may be slower (data download)

### Backtest Speed
- **Short periods** (1-3 months): < 5 seconds
- **Long periods** (1+ year, daily): 5-15 seconds
- **Intraday strategies**: Depends on data volume

### Recommendations
- Start with **1d timeframe** for longer date ranges
- Use **intraday** (5m, 15m, 1h) for recent periods only
- Test on well-known symbols first (AAPL, MSFT, etc.)

## Limitations

1. **Slippage**: Not modeled (assumes fill at signal price)
2. **Liquidity**: Not considered (assumes all trades execute)
3. **Market Impact**: Not included (assumes no price impact)
4. **Spread**: Only commission is factored in
5. **Look-ahead Bias**: Indicators calculated correctly to avoid

## Error Handling

The system handles:
- **Invalid symbols**: Returns 404 with error message
- **No data available**: Alerts user to try different dates
- **Network errors**: Displays connection error
- **Invalid parameters**: Frontend validation + backend checks

## Integration with Strategy Builder

You can backtest strategies created in the **Strategies** page:
1. Create strategy with specific symbol and type
2. Go to **Backtest** page
3. Select matching strategy type and symbol
4. Run backtest to see how it would have performed

## Next Steps

### Planned Enhancements
- [ ] Save backtest results to database
- [ ] Compare multiple strategies side-by-side
- [ ] Monte Carlo simulation
- [ ] Walk-forward optimization
- [ ] Parameter optimization grid search
- [ ] Export results to CSV/PDF
- [ ] Equity curve visualization chart
- [ ] Individual trade visualization on price chart
- [ ] Advanced risk metrics (Sortino, Calmar)
- [ ] Sector/market correlation analysis

### Integration with HFT Bot
Currently, backtests are simulated in Python. Future integration:
1. Export strategy config to HFT bot YAML
2. Run backtest in C++ HFT engine
3. Compare Python vs C++ results
4. Deploy best strategies to live trading

## Technical Stack

- **Backend**: FastAPI + yfinance + pandas + numpy
- **Data Source**: Yahoo Finance (via yfinance library)
- **Calculation**: Pure Python (pandas vectorized operations)
- **Frontend**: React + Recharts (ready for equity curve plotting)

## Files Modified

### Backend
- `/ai-bot/api_server.py`: Added `/backtest` endpoint (lines 85-662)

### Frontend
- `/web-ui/src/pages/Backtest.jsx`: Updated to call real API
- `/web-ui/src/services/api.js`: Added `runBacktest()` method

### Dependencies
- `yfinance>=0.2.18` (already in requirements.txt)
- `pandas>=2.0.3` (already installed)
- `numpy>=1.24.3` (already installed)

## Testing

✅ API endpoint tested successfully with AAPL
✅ Returns real performance metrics
✅ Handles errors gracefully
✅ Frontend connected and calling API
✅ Loading states working
✅ Error display working

## Troubleshooting

### "No historical data found"
- Check symbol is valid (try AAPL first)
- Verify date range (avoid future dates)
- For intraday, use recent dates only (< 60 days)

### "Network error - service may be unavailable"
- Ensure AI bot is running: `python start_all_services.py`
- Check http://localhost:8001/health
- Verify no firewall blocking port 8001

### Slow performance
- Try shorter date range
- Use daily (1d) instead of intraday
- Wait for initial data download to complete

## Support

For issues or questions:
1. Check browser console for detailed errors
2. Check AI bot logs (terminal running start_all_services.py)
3. Verify all services are healthy: http://localhost:8000/health

---

**Status**: ✅ Fully Functional
**Last Updated**: 2025-09-30
**Version**: 1.0.0