# 🔄 System Inputs and Outputs Guide

## 🎯 System Overview

The HFT News Analysis System processes **financial news** through multiple stages to generate **trading signals**. Here's the complete input/output flow:

---

## 📥 **SYSTEM INPUTS**

### 1. **Primary Inputs**
```python
# Basic required inputs
symbol = "AAPL"           # Stock ticker symbol (string)
limit = 20                # Max articles to fetch (int)
api_keys = {              # API credentials (dict)
    "anthropic_api_key": "sk-...",
    "news_api_key": "...",
    "alpha_vantage_key": "..."
}
```

### 2. **Configuration Inputs**
```python
# System configuration
config = {
    "risk_tolerance": 0.5,        # Risk level (0.0-1.0)
    "max_position_size": 100000,  # Max trade size (USD)
    "confidence_threshold": 0.7,  # Min confidence (0.0-1.0)
    "time_horizon": "short_term", # Trading timeframe
    "news_recency_hours": 24      # How recent news to consider
}
```

### 3. **Optional Parameters**
```python
# Analysis parameters
analysis_params = {
    "sentiment_bias": None,       # "positive", "negative", or None
    "max_articles": 50,          # Processing limit
    "include_sources": ["yahoo", "google"],  # Specific sources
    "custom_prompts": {...}       # Custom LLM prompts
}
```

---

## 🔄 **DATA FLOW & TRANSFORMATIONS**

### **Stage 1: News Fetching**
```
INPUT:  symbol="AAPL", limit=10, sources=["yahoo", "google"]
        ↓
NEWS    Raw news data from APIs
        ↓
OUTPUT: List[NewsArticle]
```

**NewsArticle Structure:**
```python
@dataclass
class NewsArticle:
    title: str              # "AAPL Reports Strong Q4 Earnings"
    content: str           # Full article text (truncated if long)
    url: str               # "https://finance.yahoo.com/..."
    published_date: datetime  # 2024-01-15 09:30:00
    source: str            # "yahoo_finance"
    metadata: dict         # {"publisher": "Yahoo", "type": "earnings"}
```

### **Stage 2: Analysis Processing**
```
INPUT:  List[NewsArticle] + symbol="AAPL"
        ↓
LLM     Sentiment analysis, event detection, volatility assessment
        ↓
OUTPUT: Dict[str, AnalysisResult]
```

**AnalysisResult Structure:**
```python
# Sentiment Analysis Output
@dataclass
class SentimentResult:
    sentiment_score: float = 0.0    # -1.0 (negative) to 1.0 (positive)
    sentiment_label: str = "neutral" # "very_negative", "negative", "neutral", "positive", "very_positive"
    key_phrases: List[str] = []     # ["beating expectations", "strong revenue"]
    risk_indicators: List[str] = [] # ["regulatory concerns", "supply chain"]
    opportunity_signals: List[str] = [] # ["market expansion", "new products"]
    confidence: float = 0.0         # 0.0 to 1.0
    timestamp: datetime             # When analysis was performed
    processing_time_ms: float       # How long it took
```

### **Stage 3: Signal Generation**
```
INPUT:  Dict[str, AnalysisResult] + symbol="AAPL" + strategy_config
        ↓
STRATEGY Apply trading strategy logic
        ↓
OUTPUT: List[TradingSignal]
```

---

## 📤 **SYSTEM OUTPUTS**

### **1. Trading Signals (Primary Output)**
```python
@dataclass
class TradingSignal:
    symbol: str                    # "AAPL"
    signal_type: SignalType       # BUY, SELL, HOLD, STRONG_BUY, STRONG_SELL
    confidence: float             # 0.85 (85% confidence)
    time_horizon: TimeHorizon     # IMMEDIATE, SHORT_TERM, MEDIUM_TERM, LONG_TERM
    expected_return: float        # 0.03 (3% expected return)
    risk_score: float            # 0.4 (40% risk level)
    entry_price: float           # 150.25 (suggested entry price)
    stop_loss: float             # 147.00 (stop loss price)
    take_profit: float           # 155.00 (take profit price)
    rationale: str               # "Strong earnings beat with positive guidance"
    metadata: dict               # Additional strategy-specific data
    timestamp: datetime          # When signal was generated
```

### **2. Analysis Results (Intermediate Output)**
```python
# Example output from analyzer.analyze_news()
analysis_results = {
    "sentiment_analysis": SentimentResult(
        sentiment_score=0.7,
        sentiment_label="positive",
        key_phrases=["strong earnings", "revenue growth", "optimistic outlook"],
        risk_indicators=["market volatility"],
        opportunity_signals=["expansion plans", "new product launch"],
        confidence=0.85
    ),
    "event_detection": EventResult(
        detected_events={"earnings": 1, "product_launch": 1},
        event_details=[...],
        total_events=2
    ),
    "volatility_analysis": VolatilityResult(
        volatility_score=0.6,
        volatility_level="medium",
        volatility_factors=["earnings announcement", "market conditions"]
    )
}
```

### **3. System Status Output**
```python
# system_status = analyzer.get_system_status()
{
    "status": "healthy",           # "healthy", "degraded", "error"
    "llm_provider": {
        "name": "anthropic_claude_3_sonnet",
        "available": True
    },
    "news_sources": {
        "total": 3,
        "available": 2,
        "names": ["mock", "yahoo", "google"]
    },
    "analysis_modules": {
        "total": 3,
        "healthy": 3,
        "names": ["sentiment", "events", "volatility"]
    },
    "statistics": {
        "total_analyses": 45,
        "successful_analyses": 42,
        "failed_analyses": 3,
        "last_analysis_time": "2024-01-15T10:30:00Z"
    }
}
```

---

## 🔍 **Detailed Input/Output Examples**

### **Example 1: Basic Usage**
```python
# INPUT
symbol = "TSLA"
limit = 5

# PROCESS
analyzer = NewsAnalyzer(llm_provider)
news_results = analyzer.fetch_news(symbol, limit=limit)
analysis_results = analyzer.analyze_news(symbol)

# OUTPUT
print(f"Fetched {sum(len(articles) for articles in news_results.values())} articles")
# Output: "Fetched 5 articles"

for module_name, result in analysis_results.items():
    print(f"{module_name}: {result.confidence:.2f} confidence")
# Output: "sentiment_analysis: 0.85 confidence"
#         "event_detection: 0.92 confidence"
```

### **Example 2: Strategy Signal Generation**
```python
# INPUT
symbol = "AAPL"
strategy_config = StrategyConfig(risk_tolerance=0.6)

# PROCESS
strategy = NewsEventMomentumStrategy(analyzer, strategy_config)
signals = strategy.generate_signals(symbol)

# OUTPUT
for signal in signals:
    print(f"Signal: {signal.signal_type.value}")
    print(f"Confidence: {signal.confidence:.2f}")
    print(f"Expected Return: {signal.expected_return:.2%}")
    print(f"Risk Score: {signal.risk_score:.2f}")

# Output: "Signal: buy"
#         "Confidence: 0.82"
#         "Expected Return: 2.50%"
#         "Risk Score: 0.45"
```

### **Example 3: Full Pipeline**
```python
# COMPLETE INPUT/OUTPUT FLOW

# 1. INPUT: Configuration
config = {
    "symbol": "MSFT",
    "max_articles": 15,
    "risk_tolerance": 0.7,
    "confidence_threshold": 0.8
}

# 2. PROCESS: Complete Pipeline
analyzer = NewsAnalyzer(llm_provider)
strategy_manager = StrategyManager(analyzer)

# Fetch news
news_results = analyzer.fetch_news(config["symbol"], limit=config["max_articles"])

# Analyze sentiment and events
analysis_results = analyzer.analyze_news(config["symbol"])

# Generate trading signals
combined_results = strategy_manager.generate_combined_signals(config["symbol"])

# 3. OUTPUT: Final Results
{
    "symbol": "MSFT",
    "timestamp": "2024-01-15T10:30:00Z",
    "news_summary": {
        "total_articles": 15,
        "sources_used": ["yahoo", "google", "mock"],
        "date_range": "2024-01-14 to 2024-01-15"
    },
    "analysis_results": {
        "sentiment": {
            "score": 0.65,
            "label": "positive",
            "confidence": 0.87
        },
        "events": {
            "detected": ["earnings", "partnership"],
            "count": 2
        },
        "volatility": {
            "level": "medium",
            "score": 0.55
        }
    },
    "trading_signals": {
        "combined_signal": {
            "type": "BUY",
            "confidence": 0.83,
            "expected_return": 0.028,
            "risk_score": 0.42,
            "time_horizon": "short_term"
        },
        "individual_strategies": {
            "momentum": "BUY",
            "reversal": "HOLD",
            "breakout": "BUY"
        }
    },
    "recommendation": {
        "action": "BUY",
        "position_size": 75000,  # USD
        "stop_loss": 145.50,
        "take_profit": 155.20,
        "rationale": "Strong positive sentiment from recent earnings and partnership announcements"
    }
}
```

---

## ⚙️ **Input Validation & Error Handling**

### **Valid Inputs**
```python
# Symbol validation
✅ "AAPL", "TSLA", "MSFT"     # Standard tickers
✅ "BRK.A", "BRK.B"          # With periods
❌ "", "TOOLONGNAME", "123"   # Invalid formats

# Confidence validation  
✅ 0.0 to 1.0               # Valid range
❌ -0.5, 1.5, "high"        # Invalid values

# Date validation
✅ Recent articles (< 30 days)  # Preferred
⚠️  Old articles (> 30 days)    # Still processed but flagged
❌ Future dates                 # Rejected
```

### **Error Outputs**
```python
# Analysis failure output
{
    "error": "Insufficient articles found",
    "symbol": "INVALID",
    "timestamp": "2024-01-15T10:30:00Z",
    "articles_processed": 0,
    "confidence": 0.0
}

# Signal generation failure
TradingSignal(
    symbol="AAPL",
    signal_type=SignalType.HOLD,  # Default fallback
    confidence=0.0,               # No confidence due to error
    rationale="Analysis failed: API timeout",
    metadata={"error": "timeout", "retry_count": 3}
)
```

---

## 🎯 **Key Takeaways**

### **Input Requirements:**
- **Minimum**: Stock symbol (string)
- **Recommended**: API keys, configuration parameters
- **Optional**: Custom analysis parameters, specific news sources

### **Output Guarantees:**
- **Always returns**: Valid data structures (never None/undefined)
- **Error handling**: Graceful degradation with error metadata
- **Consistency**: Same format regardless of input complexity

### **Performance Characteristics:**
- **Processing time**: 1-5 seconds for basic analysis
- **Memory usage**: ~50MB for typical analysis
- **Rate limits**: Varies by news source (documented in each source)

This system provides a **clean, predictable interface** where you always know what inputs are required and what outputs you'll receive! 🚀