# 📊 Data Flow Diagrams

## 🔄 System Data Flow Overview

```mermaid
graph TD
    A[Stock Symbol Input] --> B[News Sources Factory]
    B --> C[News Fetching]
    C --> D[News Articles]
    D --> E[Analysis Engine]
    E --> F[LLM Processing]
    F --> G[Analysis Results]
    G --> H[Strategy Engine]
    H --> I[Trading Signals]
    I --> J[Risk Management]
    J --> K[Final Recommendations]
```

---

## 📥 Input Processing Flow

```mermaid
flowchart LR
    subgraph "Input Layer"
        A1[Symbol: AAPL]
        A2[Limit: 20]
        A3[API Keys]
        A4[Config Parameters]
    end
    
    subgraph "Validation Layer"
        B1[Symbol Validation]
        B2[Parameter Validation]
        B3[API Key Validation]
    end
    
    subgraph "Processing Layer"
        C1[News Source Selection]
        C2[Rate Limit Check]
        C3[Request Formation]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B2
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
```

---

## 📰 News Fetching Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant Analyzer
    participant Factory
    participant NewsSource
    participant API
    
    Client->>Analyzer: fetch_news("AAPL", limit=10)
    Analyzer->>Factory: create_source("yahoo")
    Factory->>NewsSource: YahooFinanceSource()
    NewsSource->>API: GET /finance/news?symbol=AAPL
    API-->>NewsSource: Raw news data
    NewsSource-->>Analyzer: List[NewsArticle]
    Analyzer-->>Client: Structured articles
```

---

## 🧠 Analysis Processing Flow

```mermaid
graph TB
    subgraph "Input Data"
        A[NewsArticle Objects]
        B[Symbol: AAPL]
        C[Analysis Modules Config]
    end
    
    subgraph "Analysis Engine"
        D[Module Orchestrator]
        D --> E[Sentiment Analysis]
        D --> F[Event Detection]
        D --> G[Volatility Analysis]
    end
    
    subgraph "LLM Processing"
        E --> H[Anthropic Claude]
        F --> H
        G --> H
        H --> I[Structured Response]
    end
    
    subgraph "Results"
        I --> J[SentimentResult]
        I --> K[EventResult]
        I --> L[VolatilityResult]
    end
    
    A --> D
    B --> D
    C --> D
```

---

## 📊 Strategy Signal Generation

```mermaid
flowchart TD
    subgraph "Analysis Results"
        A1[Sentiment: +0.7]
        A2[Events: earnings, partnership]
        A3[Volatility: medium]
    end
    
    subgraph "Strategy Processing"
        B1[Momentum Strategy]
        B2[Reversal Strategy]
        B3[Breakout Strategy]
    end
    
    subgraph "Signal Aggregation"
        C1[Confidence Calculation]
        C2[Risk Assessment]
        C3[Position Sizing]
    end
    
    subgraph "Final Output"
        D1[TradingSignal]
        D2[BUY/SELL/HOLD]
        D3[Confidence: 0.83]
        D4[Risk Score: 0.42]
    end
    
    A1 --> B1
    A1 --> B2
    A2 --> B1
    A2 --> B3
    A3 --> B2
    A3 --> B3
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    C1 --> D1
    C2 --> D3
    C3 --> D4
```

---

## 🔄 Complete Data Transformation Chain

```mermaid
graph LR
    subgraph "Stage 1: Input"
        A[symbol="AAPL"<br/>limit=10<br/>sources=["yahoo"]]
    end
    
    subgraph "Stage 2: Fetch"
        B[Raw HTML/JSON<br/>from news APIs]
    end
    
    subgraph "Stage 3: Parse"
        C[NewsArticle[]<br/>- title<br/>- content<br/>- date<br/>- source]
    end
    
    subgraph "Stage 4: Analyze"
        D[AnalysisResult{}<br/>- sentiment<br/>- events<br/>- volatility]
    end
    
    subgraph "Stage 5: Strategy"
        E[TradingSignal[]<br/>- signal_type<br/>- confidence<br/>- risk_score]
    end
    
    subgraph "Stage 6: Output"
        F[Final Recommendation<br/>BUY $75,000<br/>Stop: $145.50<br/>Target: $155.20]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

---

## 🏗️ System Architecture Data Flow

```mermaid
graph TB
    subgraph "External APIs"
        API1[Yahoo Finance API]
        API2[Google News API]
        API3[Anthropic Claude API]
    end
    
    subgraph "Interface Layer"
        I1[INewsSource]
        I2[IAnalyzer]
        I3[ILLMProvider]
        I4[IStrategy]
    end
    
    subgraph "Implementation Layer"
        IMPL1[YahooFinanceSource]
        IMPL2[NewsAnalyzer]
        IMPL3[AnthropicLLMProvider]
        IMPL4[MomentumStrategy]
    end
    
    subgraph "Core Processing"
        CORE1[News Fetching Engine]
        CORE2[Analysis Engine]
        CORE3[Strategy Engine]
        CORE4[Signal Aggregator]
    end
    
    subgraph "Data Types"
        DT1[NewsArticle]
        DT2[AnalysisResult]
        DT3[TradingSignal]
    end
    
    API1 --> IMPL1
    API2 --> IMPL1
    API3 --> IMPL3
    
    I1 --> IMPL1
    I2 --> IMPL2
    I3 --> IMPL3
    I4 --> IMPL4
    
    IMPL1 --> CORE1
    IMPL2 --> CORE2
    IMPL3 --> CORE2
    IMPL4 --> CORE3
    
    CORE1 --> DT1
    CORE2 --> DT2
    CORE3 --> DT3
    CORE4 --> DT3
```

---

## 📈 Real-Time Processing Flow

```mermaid
sequenceDiagram
    participant Market as Market Events
    participant System as HFT System
    participant News as News Sources
    participant LLM as Claude API
    participant Strategy as Strategy Engine
    participant Risk as Risk Manager
    participant Broker as Trading System
    
    Market->>System: Market opens
    System->>News: fetch_latest_news("AAPL")
    News-->>System: List[NewsArticle]
    
    System->>LLM: analyze_sentiment(articles)
    LLM-->>System: SentimentResult
    
    System->>LLM: detect_events(articles)
    LLM-->>System: EventResult
    
    System->>Strategy: generate_signals(analysis)
    Strategy-->>System: TradingSignal
    
    System->>Risk: validate_signal(signal)
    Risk-->>System: Approved/Rejected
    
    alt Signal Approved
        System->>Broker: execute_trade(signal)
        Broker-->>System: Execution confirmation
    else Signal Rejected
        System->>System: Log rejection reason
    end
```

---

## 🔍 Error Handling Flow

```mermaid
flowchart TD
    A[Process Start] --> B{API Available?}
    B -->|Yes| C[Fetch Data]
    B -->|No| D[Use Fallback Source]
    
    C --> E{Data Valid?}
    E -->|Yes| F[Process Normally]
    E -->|No| G[Data Validation Error]
    
    D --> H{Fallback Works?}
    H -->|Yes| F
    H -->|No| I[System Degraded Mode]
    
    F --> J[Analysis Complete]
    G --> K[Partial Results]
    I --> L[Mock Data Mode]
    
    J --> M[Success Response]
    K --> N[Warning Response]
    L --> O[Degraded Response]
```

---

## 🎯 Performance Optimization Flow

```mermaid
graph LR
    subgraph "Parallel Processing"
        A1[News Source 1] --> D[Result Aggregator]
        A2[News Source 2] --> D
        A3[News Source 3] --> D
    end
    
    subgraph "Batch Analysis"
        D --> B1[Batch Articles]
        B1 --> B2[Single LLM Call]
        B2 --> B3[Parse Multiple Results]
    end
    
    subgraph "Caching Layer"
        C1[Article Cache]
        C2[Analysis Cache]
        C3[Signal Cache]
    end
    
    subgraph "Strategy Parallel"
        B3 --> S1[Strategy 1]
        B3 --> S2[Strategy 2]
        B3 --> S3[Strategy 3]
    end
    
    S1 --> E[Final Signal]
    S2 --> E
    S3 --> E
    
    C1 -.-> A1
    C2 -.-> B2
    C3 -.-> E
```

---

## 🏃‍♂️ Quick Reference: Data Flow Summary

### Input → Processing → Output

1. **Input Stage**
   - Symbol, limit, configuration
   - API keys and parameters
   - Validation and sanitization

2. **Fetching Stage**
   - News source selection
   - Parallel API calls
   - Data normalization

3. **Analysis Stage**
   - LLM-based sentiment analysis
   - Event detection and classification
   - Volatility assessment

4. **Strategy Stage**
   - Multiple strategy evaluation
   - Signal confidence calculation
   - Risk-adjusted recommendations

5. **Output Stage**
   - Trading signals with metadata
   - Risk management parameters
   - Execution recommendations

### Key Data Transformations

| Stage | Input Type | Output Type | Purpose |
|-------|-----------|-------------|---------|
| Fetching | `str` symbol | `List[NewsArticle]` | Raw news data |
| Analysis | `List[NewsArticle]` | `Dict[str, AnalysisResult]` | Structured insights |
| Strategy | `AnalysisResult` | `List[TradingSignal]` | Trading decisions |
| Risk | `TradingSignal` | `TradingSignal` | Risk-adjusted signals |

**🚀 This flow ensures consistent, reliable data transformation from raw market news to actionable trading signals!**