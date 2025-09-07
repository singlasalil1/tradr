"""
Base data types used throughout the system.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum


@dataclass
class NewsArticle:
    """Represents a news article."""
    title: str
    content: str
    url: str
    published_date: datetime
    source: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate article data after initialization."""
        if not self.title.strip():
            raise ValueError("Article title cannot be empty")
        if not self.content.strip():
            raise ValueError("Article content cannot be empty")
    
    def get_age_hours(self) -> float:
        """Get article age in hours."""
        return (datetime.now() - self.published_date).total_seconds() / 3600
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'title': self.title,
            'content': self.content,
            'url': self.url,
            'published_date': self.published_date.isoformat(),
            'source': self.source,
            'metadata': self.metadata
        }


class SignalType(Enum):
    """Trading signal types."""
    STRONG_BUY = "strong_buy"
    BUY = "buy"
    HOLD = "hold"
    SELL = "sell"
    STRONG_SELL = "strong_sell"
    
    def to_numeric(self) -> float:
        """Convert signal to numeric value for calculations."""
        mapping = {
            SignalType.STRONG_SELL: -1.0,
            SignalType.SELL: -0.5,
            SignalType.HOLD: 0.0,
            SignalType.BUY: 0.5,
            SignalType.STRONG_BUY: 1.0
        }
        return mapping[self]


class TimeHorizon(Enum):
    """Time horizons for trading strategies."""
    IMMEDIATE = "immediate"      # < 1 minute
    SHORT_TERM = "short_term"    # 1-60 minutes  
    MEDIUM_TERM = "medium_term"  # 1-24 hours
    LONG_TERM = "long_term"      # > 24 hours


class ConfidenceLevel(Enum):
    """Confidence levels for analysis results."""
    VERY_LOW = "very_low"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"
    
    @classmethod
    def from_score(cls, score: float) -> 'ConfidenceLevel':
        """Convert numeric confidence score to enum."""
        if score >= 0.9:
            return cls.VERY_HIGH
        elif score >= 0.7:
            return cls.HIGH
        elif score >= 0.5:
            return cls.MEDIUM
        elif score >= 0.3:
            return cls.LOW
        else:
            return cls.VERY_LOW


@dataclass
class TradingSignal:
    """Represents a trading signal."""
    symbol: str
    signal_type: SignalType
    confidence: float
    time_horizon: TimeHorizon
    expected_return: float
    risk_score: float
    entry_price: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    rationale: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate signal data after initialization."""
        if not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1")
        if not 0 <= self.risk_score <= 1:
            raise ValueError("Risk score must be between 0 and 1")
    
    @property
    def confidence_level(self) -> ConfidenceLevel:
        """Get confidence level enum."""
        return ConfidenceLevel.from_score(self.confidence)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'symbol': self.symbol,
            'signal_type': self.signal_type.value,
            'confidence': self.confidence,
            'confidence_level': self.confidence_level.value,
            'time_horizon': self.time_horizon.value,
            'expected_return': self.expected_return,
            'risk_score': self.risk_score,
            'entry_price': self.entry_price,
            'stop_loss': self.stop_loss,
            'take_profit': self.take_profit,
            'rationale': self.rationale,
            'metadata': self.metadata,
            'timestamp': self.timestamp.isoformat()
        }


@dataclass
class AnalysisResult:
    """Base class for analysis results."""
    module_name: str
    timestamp: datetime
    confidence: float
    processing_time_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate result data after initialization."""
        if not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1")
    
    @property
    def confidence_level(self) -> ConfidenceLevel:
        """Get confidence level enum."""
        return ConfidenceLevel.from_score(self.confidence)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'module_name': self.module_name,
            'timestamp': self.timestamp.isoformat(),
            'confidence': self.confidence,
            'confidence_level': self.confidence_level.value,
            'processing_time_ms': self.processing_time_ms,
            'metadata': self.metadata
        }


@dataclass
class SentimentResult(AnalysisResult):
    """Sentiment analysis specific result."""
    sentiment_score: float = 0.0  # -1 to 1
    sentiment_label: str = "neutral"
    key_phrases: List[str] = field(default_factory=list)
    risk_indicators: List[str] = field(default_factory=list)
    opportunity_signals: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        super().__post_init__()
        if not -1 <= self.sentiment_score <= 1:
            raise ValueError("Sentiment score must be between -1 and 1")


@dataclass  
class EventResult(AnalysisResult):
    """Event detection specific result."""
    detected_events: Dict[str, int] = field(default_factory=dict)
    event_details: List[Dict[str, Any]] = field(default_factory=list)
    total_events: int = 0
    
    def __post_init__(self):
        super().__post_init__()
        if self.total_events != sum(self.detected_events.values()):
            self.total_events = sum(self.detected_events.values())


@dataclass
class VolatilityResult(AnalysisResult):
    """Volatility analysis specific result."""
    volatility_score: float = 0.5  # 0 to 1
    volatility_level: str = "medium"
    volatility_factors: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        super().__post_init__()
        if not 0 <= self.volatility_score <= 1:
            raise ValueError("Volatility score must be between 0 and 1")