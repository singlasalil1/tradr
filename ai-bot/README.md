# 🚀 Modular HFT News Analysis System

A **professional-grade**, **modular**, and **extensible** news analysis system built with **Object-Oriented Programming principles**, **clean interfaces**, and **design patterns** for generating high-frequency trading (HFT) strategies from financial news.

## 🏗️ Architecture Overview

The system follows **SOLID principles** with a clean separation of concerns:

```
📁 src/
├── 🔌 interfaces/          # Core interfaces & contracts
│   ├── news_source_interface.py    # News source contracts
│   ├── analyzer_interface.py       # Analysis module contracts  
│   ├── strategy_interface.py       # Trading strategy contracts
│   ├── config_interface.py         # Configuration contracts
│   └── base_types.py              # Shared data types
│
├── 📰 news_sources/        # News data source implementations
│   ├── base.py            # Abstract base class
│   ├── yahoo_finance.py   # Yahoo Finance integration
│   ├── google_news.py     # Google News RSS feeds
│   ├── mock_source.py     # Mock source for testing
│   └── factory.py         # Factory pattern implementation
│
├── 🧠 analysis/           # Analysis module implementations  
│   ├── base.py           # Abstract analysis module
│   ├── sentiment.py      # Financial sentiment analysis
│   ├── events.py         # Corporate event detection
│   ├── volatility.py     # Volatility impact analysis
│   └── factory.py        # Analysis module factory
│
├── 📊 strategies/         # HFT trading strategies
│   ├── base.py           # Strategy base classes
│   ├── momentum.py       # News momentum strategies
│   ├── reversal.py       # Sentiment reversal strategies
│   └── manager.py        # Strategy orchestration
│
├── ⚙️ config/            # Configuration management
│   ├── manager.py        # Configuration manager
│   ├── validator.py      # Config validation
│   └── secrets.py        # Secret management
│
├── 🛠️ utils/             # Utility functions
│   ├── logging.py        # Logging utilities
│   ├── caching.py        # Caching mechanisms
│   └── metrics.py        # Performance metrics
│
└── 🔧 core/              # Core system components
    ├── analyzer.py       # Main news analyzer
    └── llm_provider.py   # LLM provider implementations
```

## ✨ Key Features

### 🔌 **Interface-Driven Design**
- **Clean contracts** for all major components
- **Easy extension** and **customization**
- **Dependency injection** support
- **Mock implementations** for testing

### 📰 **Modular News Sources** 
- **Pluggable architecture** with factory pattern
- **Built-in sources**: Yahoo Finance, Google News, Mock
- **Easy integration** of custom sources
- **Rate limiting** and **error handling**

### 🧠 **Advanced Analysis Modules**
- **Financial sentiment analysis** with LLM integration
- **Corporate event detection** and classification
- **Volatility impact assessment**
- **Extensible analysis framework**

### 📊 **Professional HFT Strategies**
- **Strategy pattern** implementation
- **Signal combination** and **weighting**
- **Risk management** integration
- **Backtesting** support

### ⚙️ **Enterprise Configuration**
- **YAML/JSON** configuration support
- **Environment variable** overrides
- **Schema validation**
- **Hot configuration** reloading

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd hft-news-analyzer

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from src.core.analyzer import NewsAnalyzer
from src.core.llm_provider import AnthropicLLMProvider
from src.news_sources.factory import NewsSourceFactory
from src.analysis.sentiment import SentimentAnalysisModule

# 1. Initialize LLM Provider
llm_provider = AnthropicLLMProvider("your-anthropic-api-key")

# 2. Create News Analyzer
analyzer = NewsAnalyzer(llm_provider)

# 3. Add News Sources
mock_source = NewsSourceFactory.create_source('mock')
yahoo_source = NewsSourceFactory.create_source('yahoo')

analyzer.add_news_source('mock', mock_source)
analyzer.add_news_source('yahoo', yahoo_source)

# 4. Add Analysis Modules
sentiment_module = SentimentAnalysisModule(llm_provider)
analyzer.add_analysis_module(sentiment_module)

# 5. Analyze News
symbol = "AAPL"
news_results = analyzer.fetch_news(symbol, limit=10)
analysis_results = analyzer.analyze_news(symbol)

# 6. View Results
for module_name, result in analysis_results.items():
    print(f"{module_name}: {result.confidence:.2f}")
    if hasattr(result, 'sentiment_score'):
        print(f"Sentiment: {result.sentiment_score:.2f}")
```

### Run Example

```bash
python examples/basic_usage.py
```

## 🔧 Configuration

### Environment Variables

```bash
# Required
export ANTHROPIC_API_KEY="your-anthropic-key"

# Optional
export NEWS_API_KEY="your-news-api-key"
export ALPHA_VANTAGE_KEY="your-alpha-vantage-key"
export LOG_LEVEL="INFO"
```

### Configuration File

```yaml
# config.yaml
llm:
  provider: "anthropic"
  model: "claude-3-sonnet-20240229"
  temperature: 0.1

news_sources:
  enabled: ["mock", "yahoo", "google"]
  default_limit: 20
  timeout_seconds: 30

analysis:
  modules: ["sentiment", "events", "volatility"]
  confidence_threshold: 0.7

logging:
  level: "INFO"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

## 🔌 Extending the System

### Custom News Source

```python
from src.news_sources.base import BaseNewsSource
from src.interfaces.base_types import NewsArticle

class CustomNewsSource(BaseNewsSource):
    def get_source_name(self) -> str:
        return "custom_source"
    
    def fetch_news(self, symbol: str, limit: int = 20, **kwargs) -> List[NewsArticle]:
        # Implement your news fetching logic
        articles = []
        # ... your implementation ...
        return articles
    
    def is_available(self) -> bool:
        return True  # Your availability check

# Register with factory
NewsSourceFactory.register_custom_source("custom", CustomNewsSource)
```

### Custom Analysis Module

```python
from src.analysis.base import BaseAnalysisModule
from src.interfaces.base_types import AnalysisResult

class CustomAnalysisModule(BaseAnalysisModule):
    def get_module_name(self) -> str:
        return "custom_analysis"
    
    def _perform_analysis(self, articles: List[NewsArticle], symbol: str, **kwargs) -> AnalysisResult:
        # Implement your analysis logic
        return AnalysisResult(
            module_name=self.get_module_name(),
            timestamp=datetime.now(),
            confidence=0.8,
            processing_time_ms=100.0,
            metadata={"custom_metric": 0.5}
        )
```

### Custom Trading Strategy

```python
from src.strategies.base import BaseStrategy
from src.interfaces.base_types import TradingSignal, SignalType

class CustomStrategy(BaseStrategy):
    def get_strategy_name(self) -> str:
        return "custom_strategy"
    
    def generate_signals(self, symbol: str, analysis_results: Dict[str, AnalysisResult], **kwargs) -> List[TradingSignal]:
        # Implement your strategy logic
        return [TradingSignal(
            symbol=symbol,
            signal_type=SignalType.BUY,
            confidence=0.8,
            time_horizon=TimeHorizon.SHORT_TERM,
            expected_return=0.03,
            risk_score=0.4,
            rationale="Custom strategy logic"
        )]
```

## 🧪 Testing

The system includes comprehensive testing support:

```bash
# Run basic functionality test
python examples/basic_usage.py

# Test individual components
python -c "from src.news_sources.factory import NewsSourceFactory; print(NewsSourceFactory.get_available_sources())"

# Test configuration
python -c "from src.config.manager import ConfigurationManager; cm = ConfigurationManager(); print(cm.validate_all_configs())"
```

## 📊 Performance & Monitoring

### Built-in Metrics

```python
# Get system status
status = analyzer.get_system_status()
print(f"System Status: {status['status']}")
print(f"Available Sources: {status['news_sources']['available']}")

# Get performance metrics
metrics = analyzer.get_performance_metrics()
print(f"Success Rate: {metrics['success_rate_percent']}%")
print(f"Average Response Time: {metrics.get('avg_response_time_ms', 0):.1f}ms")
```

### Logging & Debugging

```python
import logging

# Enable debug logging
logging.getLogger('src.news_sources').setLevel(logging.DEBUG)
logging.getLogger('src.analysis').setLevel(logging.DEBUG)
```

## 🔒 Security & Best Practices

### API Key Management

- Store API keys in environment variables
- Use configuration management for secure key handling
- Implement key rotation policies
- Never commit keys to version control

### Error Handling

```python
try:
    analysis_results = analyzer.analyze_news(symbol)
except Exception as e:
    logger.error(f"Analysis failed for {symbol}: {e}")
    # Implement fallback logic
```

### Rate Limiting

```python
# Configure rate limits
source_config = {
    'rate_limits': {
        'requests_per_minute': 30,
        'requests_per_hour': 1800
    }
}

source = NewsSourceFactory.create_source('yahoo', source_config)
```

## 🚨 Important Notes

### Trading Risk Disclaimer

**⚠️ HIGH RISK WARNING**
- This system is for **educational and research purposes only**
- **All trading involves substantial risk of loss**
- **Past performance does not guarantee future results**
- **Never risk capital you cannot afford to lose**
- **Always consult with financial professionals before trading**
- **Thoroughly backtest strategies before live deployment**

### Production Considerations

1. **Compliance**: Ensure regulatory compliance for your jurisdiction
2. **Risk Management**: Implement position sizing and stop-losses
3. **Monitoring**: Add comprehensive system monitoring
4. **Backtesting**: Validate strategies with historical data
5. **Failsafes**: Implement circuit breakers and emergency stops

## 📈 Roadmap

- [ ] **Advanced Strategies**: Mean reversion, pairs trading
- [ ] **Real-time Processing**: WebSocket news feeds  
- [ ] **Backtesting Framework**: Historical strategy validation
- [ ] **Portfolio Management**: Multi-symbol optimization
- [ ] **Web Interface**: Dashboard for monitoring
- [ ] **Database Integration**: PostgreSQL/MongoDB support
- [ ] **Cloud Deployment**: AWS/GCP deployment guides

## 🤝 Contributing

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Follow** the interface patterns and OOP principles
4. **Add** comprehensive tests
5. **Submit** a pull request

### Code Style

- Follow **PEP 8** standards
- Use **type hints** throughout
- Implement **proper interfaces**
- Include **docstrings** for all public methods
- Write **unit tests** for new functionality

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 💡 Support

- **Issues**: GitHub Issues for bug reports
- **Discussions**: GitHub Discussions for questions
- **Documentation**: See `examples/` for usage patterns
- **API Reference**: See interface definitions in `src/interfaces/`

---

**Built with ❤️ using Object-Oriented Design, SOLID Principles, and Modern Python**

*Remember: This is a sophisticated system designed for professional use. Take time to understand the architecture before extending it.*