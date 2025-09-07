"""
Base strategy implementation for HFT trading strategies.
"""

import logging
from abc import ABC
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from ..interfaces.strategy_interface import IStrategy
from ..interfaces.base_types import NewsArticle, TradingSignal, AnalysisResult, SignalType, TimeHorizon
from ..interfaces.config_interface import IConfigurable

logger = logging.getLogger(__name__)


class BaseStrategy(IStrategy, IConfigurable):
    """
    Abstract base class for HFT trading strategies.
    Provides common functionality and template methods.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize base strategy.
        
        Args:
            config: Strategy configuration dictionary
        """
        self._config = config or {}
        self._is_configured = False
        
        # Strategy performance tracking
        self._performance = {
            'signals_generated': 0,
            'successful_signals': 0,
            'failed_signals': 0,
            'total_return': 0.0,
            'win_rate': 0.0,
            'last_signal_time': None
        }
        
        # Default configuration
        self._risk_tolerance = self._config.get('risk_tolerance', 0.5)
        self._max_position_size = self._config.get('max_position_size', 100000)
        self._min_confidence_threshold = self._config.get('min_confidence_threshold', 0.7)
        
        if self._config:
            self.configure(self._config)
    
    # IConfigurable implementation
    def configure(self, config: Dict[str, Any]) -> None:
        """Configure the strategy."""
        self._config.update(config)
        self._apply_configuration()
        self._is_configured = True
        logger.info(f"Configured {self.get_strategy_name()} strategy")
    
    def get_configuration(self) -> Dict[str, Any]:
        """Get current configuration."""
        return self._config.copy()
    
    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        """Validate configuration and return issues."""
        issues = []
        
        if 'risk_tolerance' in config:
            risk = config['risk_tolerance']
            if not 0 <= risk <= 1:
                issues.append("Risk tolerance must be between 0 and 1")
        
        if 'max_position_size' in config:
            size = config['max_position_size']
            if size <= 0:
                issues.append("Max position size must be positive")
        
        if 'min_confidence_threshold' in config:
            threshold = config['min_confidence_threshold']
            if not 0 <= threshold <= 1:
                issues.append("Confidence threshold must be between 0 and 1")
        
        return issues
    
    # IStrategy implementation helpers
    def get_strategy_type(self) -> str:
        """Return the type/category of this strategy."""
        return "base_strategy"
    
    def validate_parameters(self, **kwargs) -> bool:
        """Validate strategy parameters."""
        # Basic validation - can be overridden
        return True
    
    def get_risk_profile(self) -> Dict[str, Any]:
        """Get risk profile information for this strategy."""
        return {
            'risk_tolerance': self._risk_tolerance,
            'max_position_size': self._max_position_size,
            'typical_holding_period': self.get_time_horizon(),
            'volatility_tolerance': 'medium',
            'risk_level': self._calculate_risk_level()
        }
    
    # Protected methods for subclasses
    def _apply_configuration(self) -> None:
        """Apply configuration settings."""
        self._risk_tolerance = self._config.get('risk_tolerance', 0.5)
        self._max_position_size = self._config.get('max_position_size', 100000)
        self._min_confidence_threshold = self._config.get('min_confidence_threshold', 0.7)
    
    def _calculate_risk_level(self) -> str:
        """Calculate overall risk level."""
        if self._risk_tolerance >= 0.8:
            return 'high'
        elif self._risk_tolerance >= 0.5:
            return 'medium'
        else:
            return 'low'
    
    def _filter_articles_by_recency(
        self,
        articles: List[NewsArticle],
        hours_back: int = 24
    ) -> List[NewsArticle]:
        """Filter articles by recency."""
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        return [
            article for article in articles
            if article.published_date >= cutoff_time
        ]
    
    def _calculate_position_size(
        self,
        confidence: float,
        risk_score: float,
        expected_return: float
    ) -> float:
        """Calculate optimal position size."""
        # Kelly Criterion inspired position sizing
        win_prob = confidence
        avg_win = abs(expected_return) if expected_return > 0 else 0.01
        avg_loss = abs(expected_return) if expected_return < 0 else 0.01
        
        # Simplified Kelly fraction
        if avg_loss > 0:
            kelly_fraction = (win_prob * avg_win - (1 - win_prob) * avg_loss) / avg_win
            kelly_fraction = max(0, min(kelly_fraction, 0.25))  # Cap at 25%
        else:
            kelly_fraction = 0.1
        
        # Adjust for risk tolerance and risk score
        risk_adjustment = (1 - risk_score) * self._risk_tolerance
        position_fraction = kelly_fraction * risk_adjustment
        
        return min(self._max_position_size * position_fraction, self._max_position_size)
    
    def _create_trading_signal(
        self,
        symbol: str,
        signal_type: SignalType,
        confidence: float,
        expected_return: float,
        risk_score: float,
        rationale: str,
        time_horizon: TimeHorizon = TimeHorizon.SHORT_TERM,
        metadata: Optional[Dict[str, Any]] = None
    ) -> TradingSignal:
        """Create a trading signal with validation."""
        
        # Validate confidence threshold
        if confidence < self._min_confidence_threshold:
            logger.debug(f"Signal confidence {confidence:.2f} below threshold {self._min_confidence_threshold}")
            return None
        
        # Calculate position size
        position_size = self._calculate_position_size(confidence, risk_score, expected_return)
        
        # Create signal
        signal = TradingSignal(
            symbol=symbol,
            signal_type=signal_type,
            confidence=confidence,
            time_horizon=time_horizon,
            expected_return=expected_return,
            risk_score=risk_score,
            rationale=rationale,
            metadata=metadata or {}
        )
        
        # Add strategy-specific metadata
        signal.metadata.update({
            'strategy_name': self.get_strategy_name(),
            'strategy_type': self.get_strategy_type(),
            'position_size': position_size,
            'risk_tolerance': self._risk_tolerance
        })
        
        # Update performance tracking
        self._performance['signals_generated'] += 1
        self._performance['last_signal_time'] = datetime.now()
        
        return signal
    
    def _extract_sentiment_score(self, analysis_results: Dict[str, AnalysisResult]) -> float:
        """Extract sentiment score from analysis results."""
        if 'sentiment_analysis' in analysis_results:
            result = analysis_results['sentiment_analysis']
            if hasattr(result, 'sentiment_score'):
                return result.sentiment_score
        return 0.0
    
    def _extract_volatility_score(self, analysis_results: Dict[str, AnalysisResult]) -> float:
        """Extract volatility score from analysis results."""
        if 'volatility_analysis' in analysis_results:
            result = analysis_results['volatility_analysis']
            if hasattr(result, 'volatility_score'):
                return result.volatility_score
        return 0.5  # Medium volatility default
    
    def _extract_event_indicators(self, analysis_results: Dict[str, AnalysisResult]) -> List[str]:
        """Extract event indicators from analysis results."""
        events = []
        if 'event_detection' in analysis_results:
            result = analysis_results['event_detection']
            if hasattr(result, 'metadata') and 'detected_events' in result.metadata:
                events = list(result.metadata['detected_events'].keys())
        return events
    
    # Performance tracking methods
    def update_signal_performance(
        self,
        signal: TradingSignal,
        actual_return: float,
        success: bool
    ) -> None:
        """Update signal performance tracking."""
        self._performance['total_return'] += actual_return
        
        if success:
            self._performance['successful_signals'] += 1
        else:
            self._performance['failed_signals'] += 1
        
        # Update win rate
        total_evaluated = self._performance['successful_signals'] + self._performance['failed_signals']
        if total_evaluated > 0:
            self._performance['win_rate'] = self._performance['successful_signals'] / total_evaluated
        
        logger.info(f"Updated performance for {self.get_strategy_name()}: {actual_return:.2%} return")
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for this strategy."""
        return self._performance.copy()
    
    def reset_performance_tracking(self) -> None:
        """Reset performance tracking."""
        self._performance = {
            'signals_generated': 0,
            'successful_signals': 0,
            'failed_signals': 0,
            'total_return': 0.0,
            'win_rate': 0.0,
            'last_signal_time': None
        }
        logger.info(f"Reset performance tracking for {self.get_strategy_name()}")
    
    def __str__(self) -> str:
        """String representation."""
        return (
            f"{self.get_strategy_name()}("
            f"signals={self._performance['signals_generated']}, "
            f"win_rate={self._performance['win_rate']:.2%})"
        )