# 🔌 API Interfaces Documentation

## 📋 Interface Overview

The HFT News Analysis System is built on a clean interface-driven architecture that ensures modularity, testability, and extensibility. Each component implements well-defined interfaces.

---

## 📰 INewsSource Interface

**Location:** `src/interfaces/news_source_interface.py`

### Purpose
Defines the contract for all news sources that can fetch financial news articles.

### Interface Definition

```python
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from .base_types import NewsArticle

class INewsSource(ABC):
    """Interface for news sources that can fetch financial news."""
    
    @abstractmethod
    def get_source_name(self) -> str:
        """Return the name identifier of this news source."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the news source is currently available."""
        pass
    
    @abstractmethod
    def fetch_news(self, symbol: str, limit: int = 20, **kwargs) -> List[NewsArticle]:
        """Fetch news articles for the given symbol."""
        pass
    
    @abstractmethod
    def get_rate_limit(self) -> Dict[str, Any]:
        """Return rate limiting information for this source."""
        pass
```

### Implementation Examples

#### Yahoo Finance Source
```python
class YahooFinanceSource(BaseNewsSource):
    def get_source_name(self) -> str:
        return "yahoo_finance"
    
    def is_available(self) -> bool:
        # Check API endpoint availability
        return self._check_endpoint_health()
    
    def fetch_news(self, symbol: str, limit: int = 20, **kwargs) -> List[NewsArticle]:
        # Implementation for Yahoo Finance API
        response = self._make_api_request(symbol, limit)
        return self._parse_response(response)
```

#### Mock Source for Testing
```python
class SimpleMockNewsSource(BaseNewsSource):
    def get_source_name(self) -> str:
        return "simple_mock"
    
    def fetch_news(self, symbol: str, limit: int = 20, **kwargs) -> List[NewsArticle]:
        # Generate mock articles for testing
        return self._generate_mock_articles(symbol, limit)
```

### Usage Patterns

```python
# Factory pattern usage
source = NewsSourceFactory.create_source("yahoo", config)

# Direct usage
articles = source.fetch_news("AAPL", limit=10)
rate_info = source.get_rate_limit()

# Availability check
if source.is_available():
    articles = source.fetch_news(symbol)
else:
    # Use fallback source
    pass
```

---

## 🧠 IAnalyzer Interface

**Location:** `src/interfaces/analyzer_interface.py`

### Purpose
Defines the contract for news analysis components that process articles and generate insights.

### Interface Definition

```python
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from .base_types import NewsArticle, AnalysisResult

class IAnalyzer(ABC):
    """Interface for news analysis components."""
    
    @abstractmethod
    def analyze_news(
        self,
        symbol: str,
        articles: Optional[List[NewsArticle]] = None,
        modules: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, AnalysisResult]:
        """Analyze news articles and return structured results."""
        pass
    
    @abstractmethod
    def fetch_news(
        self,
        symbol: str,
        sources: Optional[List[str]] = None,
        limit: int = 20,
        **kwargs
    ) -> Dict[str, List[NewsArticle]]:
        """Fetch news from configured sources."""
        pass
    
    @abstractmethod
    def get_available_modules(self) -> List[str]:
        """Return list of available analysis modules."""
        pass
```

### Implementation Example

```python
class NewsAnalyzer(IAnalyzer, IConfigurable):
    def analyze_news(
        self,
        symbol: str,
        articles: Optional[List[NewsArticle]] = None,
        modules: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, AnalysisResult]:
        
        # Fetch articles if not provided
        if articles is None:
            news_results = self.fetch_news(symbol, **kwargs)
            articles = self._flatten_articles(news_results)
        
        # Run analysis modules
        results = {}
        active_modules = modules or self.get_available_modules()
        
        for module_name in active_modules:
            if module_name in self._analysis_modules:
                module = self._analysis_modules[module_name]
                results[module_name] = module.analyze(symbol, articles)
        
        return results
```

### Usage Patterns

```python
# Initialize analyzer
analyzer = NewsAnalyzer(llm_provider)
analyzer.add_news_source("yahoo", yahoo_source)

# Analyze with default modules
results = analyzer.analyze_news("AAPL")

# Analyze with specific modules
results = analyzer.analyze_news("AAPL", modules=["sentiment", "events"])

# Pre-fetch articles then analyze
articles = analyzer.fetch_news("AAPL", sources=["yahoo", "google"])
results = analyzer.analyze_news("AAPL", articles=articles["yahoo"])
```

---

## 🤖 ILLMProvider Interface

**Location:** `src/interfaces/llm_interface.py`

### Purpose
Abstracts LLM providers (Anthropic, OpenAI, etc.) to enable consistent interaction patterns.

### Interface Definition

```python
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class ILLMProvider(ABC):
    """Interface for Large Language Model providers."""
    
    @abstractmethod
    def generate_response(self, prompt: str, **kwargs) -> str:
        """Generate a text response from the given prompt."""
        pass
    
    @abstractmethod
    def generate_structured_response(
        self,
        prompt: str,
        response_schema: Dict[str, Any],
        **kwargs
    ) -> Dict[str, Any]:
        """Generate a structured response matching the given schema."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the LLM provider is currently available."""
        pass
    
    @abstractmethod
    def get_provider_info(self) -> Dict[str, Any]:
        """Return information about this LLM provider."""
        pass
```

### Implementation Example

```python
class AnthropicLLMProvider(ILLMProvider, IConfigurable):
    def generate_structured_response(
        self,
        prompt: str,
        response_schema: Dict[str, Any],
        **kwargs
    ) -> Dict[str, Any]:
        
        # Add schema instructions to prompt
        schema_prompt = self._build_schema_prompt(prompt, response_schema)
        
        # Call Anthropic API
        response = self.llm.invoke(schema_prompt)
        
        # Parse and validate response
        return self._parse_structured_response(response.content, response_schema)
    
    def is_available(self) -> bool:
        return self._test_api_connection()
```

### Usage Patterns

```python
# Initialize provider
llm = AnthropicLLMProvider(api_key="sk-...")

# Generate structured analysis
schema = {
    "sentiment_score": "float between -1 and 1",
    "key_phrases": "list of strings",
    "confidence": "float between 0 and 1"
}

result = llm.generate_structured_response(prompt, schema)

# Simple text generation
response = llm.generate_response("Analyze this news: ...")
```

---

## 📊 IStrategy Interface

**Location:** `src/interfaces/strategy_interface.py`

### Purpose
Defines the contract for trading strategies that generate signals from analysis results.

### Interface Definition

```python
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from .base_types import TradingSignal, AnalysisResult

class IStrategy(ABC):
    """Interface for trading strategies."""
    
    @abstractmethod
    def generate_signals(
        self,
        symbol: str,
        analysis_results: Dict[str, AnalysisResult],
        **kwargs
    ) -> List[TradingSignal]:
        """Generate trading signals based on analysis results."""
        pass
    
    @abstractmethod
    def get_strategy_name(self) -> str:
        """Return the name of this strategy."""
        pass
    
    @abstractmethod
    def get_strategy_parameters(self) -> Dict[str, Any]:
        """Return current strategy parameters."""
        pass
    
    @abstractmethod
    def validate_signal(self, signal: TradingSignal) -> bool:
        """Validate that a generated signal meets strategy requirements."""
        pass
```

### Implementation Example

```python
class NewsEventMomentumStrategy(BaseStrategy):
    def generate_signals(
        self,
        symbol: str,
        analysis_results: Dict[str, AnalysisResult],
        **kwargs
    ) -> List[TradingSignal]:
        
        signals = []
        
        # Extract results
        sentiment = analysis_results.get("sentiment_analysis")
        events = analysis_results.get("event_detection")
        
        if sentiment and events:
            # Apply momentum strategy logic
            signal_type = self._determine_signal_type(sentiment, events)
            confidence = self._calculate_confidence(sentiment, events)
            
            if confidence >= self.config.confidence_threshold:
                signal = self._create_signal(
                    symbol, signal_type, confidence, sentiment, events
                )
                
                if self.validate_signal(signal):
                    signals.append(signal)
        
        return signals
```

### Usage Patterns

```python
# Initialize strategy with configuration
strategy = NewsEventMomentumStrategy(StrategyConfig(
    risk_tolerance=0.6,
    confidence_threshold=0.7
))

# Generate signals from analysis
signals = strategy.generate_signals("AAPL", analysis_results)

# Validate individual signals
for signal in signals:
    if strategy.validate_signal(signal):
        # Execute signal
        pass
```

---

## ⚙️ IConfigurable Interface

**Location:** `src/interfaces/configurable_interface.py`

### Purpose
Provides a common configuration interface for all system components.

### Interface Definition

```python
from abc import ABC, abstractmethod
from typing import Dict, Any, List

class IConfigurable(ABC):
    """Interface for components that support configuration."""
    
    @abstractmethod
    def configure(self, config: Dict[str, Any]) -> None:
        """Apply configuration settings to the component."""
        pass
    
    @abstractmethod
    def get_configuration(self) -> Dict[str, Any]:
        """Return current configuration settings."""
        pass
    
    @abstractmethod
    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        """Validate configuration and return any issues found."""
        pass
    
    @abstractmethod
    def get_default_configuration(self) -> Dict[str, Any]:
        """Return default configuration for this component."""
        pass
```

### Usage in Components

```python
class NewsAnalyzer(IAnalyzer, IConfigurable):
    def configure(self, config: Dict[str, Any]) -> None:
        # Validate first
        issues = self.validate_configuration(config)
        if issues:
            raise ConfigurationError(f"Invalid config: {issues}")
        
        # Apply configuration
        self._config.update(config)
        self._setup_components()
    
    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        issues = []
        
        if "timeout" in config and not isinstance(config["timeout"], (int, float)):
            issues.append("timeout must be a number")
        
        if "max_articles" in config and config["max_articles"] < 1:
            issues.append("max_articles must be positive")
        
        return issues
```

---

## 🔧 Configuration Schemas

### NewsAnalyzer Configuration

```python
{
    "timeout": 30.0,                    # Request timeout in seconds
    "max_articles": 50,                 # Maximum articles to process
    "parallel_sources": True,           # Fetch from sources in parallel
    "cache_articles": True,             # Enable article caching
    "cache_ttl": 3600,                 # Cache time-to-live in seconds
    "default_modules": [                # Default analysis modules to run
        "sentiment_analysis",
        "event_detection",
        "volatility_analysis"
    ],
    "llm_config": {
        "temperature": 0.1,            # LLM temperature (0-1)
        "max_tokens": 4000,            # Maximum tokens per request
        "retry_count": 3               # Number of retries on failure
    }
}
```

### Strategy Configuration

```python
{
    "risk_tolerance": 0.5,             # Risk tolerance (0-1)
    "confidence_threshold": 0.7,       # Minimum confidence for signals
    "max_position_size": 100000,       # Maximum position size in USD
    "stop_loss_pct": 0.05,            # Stop loss percentage
    "take_profit_pct": 0.15,          # Take profit percentage
    "time_horizon": "short_term",      # Trading time horizon
    "min_articles": 3,                 # Minimum articles required
    "sentiment_threshold": 0.1         # Minimum sentiment score
}
```

### News Source Configuration

```python
{
    "timeout": 15.0,                   # API request timeout
    "max_retries": 3,                  # Maximum retry attempts
    "rate_limit_delay": 1.0,           # Delay between requests
    "user_agent": "HFT-Bot/1.0",       # User agent string
    "headers": {                       # Custom headers
        "Accept": "application/json"
    },
    "params": {                        # Default parameters
        "language": "en",
        "sortBy": "publishedAt"
    }
}
```

---

## 🚀 Interface Usage Examples

### Complete System Integration

```python
from src.core.analyzer import NewsAnalyzer
from src.core.llm_provider import AnthropicLLMProvider
from src.strategies.momentum import NewsEventMomentumStrategy
from src.news_sources.factory import NewsSourceFactory

# Setup components with interfaces
llm = AnthropicLLMProvider(api_key="sk-...")
analyzer = NewsAnalyzer(llm)

# Configure components
analyzer.configure({
    "max_articles": 30,
    "timeout": 45.0,
    "parallel_sources": True
})

# Add news sources
yahoo_source = NewsSourceFactory.create_source("yahoo", config)
analyzer.add_news_source("yahoo", yahoo_source)

# Setup strategy
strategy = NewsEventMomentumStrategy(StrategyConfig(
    risk_tolerance=0.6,
    confidence_threshold=0.75
))

# Execute complete pipeline
symbol = "AAPL"

# 1. Fetch and analyze news
analysis_results = analyzer.analyze_news(symbol)

# 2. Generate trading signals
signals = strategy.generate_signals(symbol, analysis_results)

# 3. Process signals
for signal in signals:
    if strategy.validate_signal(signal):
        print(f"Signal: {signal.signal_type.value}")
        print(f"Confidence: {signal.confidence:.2f}")
        print(f"Expected Return: {signal.expected_return:.2%}")
```

### Error Handling with Interfaces

```python
def robust_analysis_pipeline(symbol: str) -> List[TradingSignal]:
    """Robust pipeline with proper error handling."""
    
    # Check component availability
    if not analyzer.llm_provider.is_available():
        logger.warning("LLM provider unavailable, using cached analysis")
        return []
    
    # Validate configuration
    config_issues = analyzer.validate_configuration(analyzer.get_configuration())
    if config_issues:
        logger.error(f"Configuration issues: {config_issues}")
        return []
    
    try:
        # Execute analysis
        analysis_results = analyzer.analyze_news(symbol)
        
        # Generate signals
        signals = strategy.generate_signals(symbol, analysis_results)
        
        # Validate signals
        validated_signals = [
            signal for signal in signals 
            if strategy.validate_signal(signal)
        ]
        
        return validated_signals
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        return []
```

---

## 📋 Interface Summary

| Interface | Purpose | Key Methods | Implementations |
|-----------|---------|-------------|-----------------|
| `INewsSource` | News fetching | `fetch_news()`, `is_available()` | Yahoo, Google, Mock |
| `IAnalyzer` | News analysis | `analyze_news()`, `fetch_news()` | NewsAnalyzer |
| `ILLMProvider` | LLM interaction | `generate_response()`, `generate_structured_response()` | Anthropic, OpenAI |
| `IStrategy` | Signal generation | `generate_signals()`, `validate_signal()` | Momentum, Reversal |
| `IConfigurable` | Configuration | `configure()`, `validate_configuration()` | All components |

## ✅ Benefits of Interface-Driven Design

1. **Modularity**: Easy to swap implementations
2. **Testability**: Mock interfaces for unit testing  
3. **Extensibility**: Add new providers without code changes
4. **Maintainability**: Clear contracts between components
5. **Flexibility**: Mix and match different implementations

**🚀 This interface architecture enables building robust, scalable HFT systems!**