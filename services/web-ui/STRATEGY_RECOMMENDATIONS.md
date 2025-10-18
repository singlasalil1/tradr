# AI-Powered Strategy Recommendations

## Overview

The Stock Analysis page now includes intelligent strategy recommendations based on FinBERT sentiment analysis. The system analyzes news sentiment and automatically suggests the best trading strategies for each stock.

## How It Works

### 1. **Sentiment Analysis**
When you search and select a stock:
- System fetches recent news articles (10 articles)
- FinBERT AI model analyzes sentiment
- Calculates average sentiment score (-1 to +1)
- Measures confidence level

### 2. **Strategy Generation Algorithm**

The system uses the following logic:

#### **Bullish Strategies** (avgScore > 0.2 & confidence > 0.6)
- ✅ **Momentum Long** (EMA Crossover, 1h)
  - Best for: Strong uptrends
  - Reason: Positive sentiment detected

- ✅ **Trend Following** (MACD Momentum, 15m)
  - Best for: Riding positive news
  - Reason: Sustained bullish sentiment

#### **Bearish Strategies** (avgScore < -0.2 & confidence > 0.6)
- ✅ **Short Setup** (RSI Reversal, 1h)
  - Best for: Downtrends
  - Reason: Negative sentiment detected

#### **Neutral/Range Strategies** (|avgScore| < 0.2 or confidence < 0.6)
- ✅ **Range Trading** (RSI Reversal, 1h)
  - Best for: Sideways markets
  - Reason: No clear trend

- ✅ **Volatility Play** (EMA Crossover, 5m)
  - Best for: Quick trades
  - Reason: Mixed signals, trade breakouts

## Features

### **Recommendation Cards**
Each recommendation shows:
- 📊 **Icon**: Visual indicator of strategy type
- 🎯 **Name**: Auto-generated strategy name with symbol
- ⏱️ **Timeframe**: Recommended trading timeframe
- 🎓 **Confidence**: High/Medium based on analysis
- 📝 **Description**: What the strategy does
- 💡 **Reason**: Why it's recommended
- 🔘 **Create Button**: One-click strategy creation

### **One-Click Strategy Creation**
- Click "Create Strategy" on any recommendation
- Strategy is automatically saved with:
  - Symbol
  - Strategy type
  - Timeframe
  - Description
- Instantly available in Strategies page

### **Navigation**
- "View All Strategies" link → Navigate to Strategies page
- See all saved strategies including AI-recommended ones

## Example Flow

1. **Search for Stock**: Type "AAPL" or "Apple"
2. **Select Stock**: Click on the search result
3. **View Analysis**: See sentiment, news, and chart
4. **Review Recommendations**: Scroll to see 2-4 strategy recommendations
5. **Create Strategy**: Click "Create Strategy" button
6. **Confirmation**: Get success message
7. **Go to Strategies**: Navigate to strategies page to see it

## Sentiment Score Interpretation

| Score Range | Sentiment | Strategy Type |
|-------------|-----------|---------------|
| > 0.2       | Bullish   | Momentum/Trend Following |
| -0.2 to 0.2 | Neutral   | Range Trading/Volatility |
| < -0.2      | Bearish   | Short/Reversal |

## Confidence Levels

- **High**: Confidence > 60% + Clear sentiment direction
- **Medium**: Low confidence OR unclear sentiment

## UI Design

### Colors
- 🟢 **Green Badge**: High confidence
- 🟡 **Yellow Badge**: Medium confidence
- 🔵 **Blue Button**: Primary action (Create)
- ⚪ **Gray Border**: Card boundaries

### Icons
- 📈 Bullish momentum
- 🚀 Trend following
- 📉 Bearish/Short
- ↔️ Range trading
- ⚡ Volatility play

## Technical Implementation

### Data Flow
```
Stock Selection
    ↓
Fetch News (AI Service)
    ↓
FinBERT Sentiment Analysis
    ↓
Calculate Average Score & Confidence
    ↓
Generate Recommendations
    ↓
Display Cards
    ↓
User Clicks "Create"
    ↓
Save to localStorage
    ↓
Show Confirmation
```

### Code Structure
```javascript
generateRecommendations(analysisData, symbol)
  → Analyzes sentiment scores
  → Returns array of recommendations

handleCreateStrategy(recommendation)
  → Creates strategy object
  → Saves to localStorage
  → Shows confirmation
```

## Future Enhancements

### Short Term
- [ ] Add backtest results to recommendations
- [ ] Show expected win rate/returns
- [ ] Add risk metrics

### Medium Term
- [ ] Historical performance of similar strategies
- [ ] Parameter optimization suggestions
- [ ] Multiple timeframe analysis

### Long Term
- [ ] Machine learning for strategy selection
- [ ] Custom strategy builder with AI assistance
- [ ] Real-time strategy performance tracking

## Benefits

1. **Speed**: Go from analysis to strategy in seconds
2. **Intelligence**: AI-powered recommendations based on real data
3. **Simplicity**: One-click strategy creation
4. **Integration**: Seamless flow from analysis to execution
5. **Actionable**: Get specific, ready-to-use strategies

## Testing

Try these stocks to see different recommendations:

- **AAPL**: Usually positive sentiment → Bullish strategies
- **TSLA**: High volatility → Multiple strategy types
- **META**: Mixed news → Range/volatility strategies

## Notes

- Recommendations update automatically when you analyze a new stock
- All created strategies appear in the Strategies page
- Strategies can be edited, deployed, or deleted later
- Recommendations are based on current sentiment (real-time)
- Different stocks will show different strategy recommendations