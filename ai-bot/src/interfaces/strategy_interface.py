"""
Strategy interface definitions.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta

from .base_types import NewsArticle, TradingSignal, AnalysisResult
from .analyzer_interface import IAnalyzer


class ITradingSignal(ABC):
    """Interface for trading signals (if we need additional methods)."""
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convert signal to dictionary representation."""
        pass
    
    @abstractmethod
    def is_valid(self) -> bool:
        """Check if signal is valid and actionable."""
        pass


class IStrategy(ABC):
    """Interface for trading strategies."""
    
    @abstractmethod
    def get_strategy_name(self) -> str:
        """Return the name of this strategy."""
        pass
    
    @abstractmethod
    def get_strategy_type(self) -> str:
        """Return the type/category of this strategy."""
        pass
    
    @abstractmethod
    def generate_signals(
        self, 
        symbol: str,
        articles: Optional[List[NewsArticle]] = None,
        analysis_results: Optional[Dict[str, AnalysisResult]] = None,
        **kwargs
    ) -> List[TradingSignal]:
        """
        Generate trading signals based on news analysis.
        
        Args:
            symbol: Stock ticker symbol
            articles: Pre-analyzed news articles (optional)
            analysis_results: Pre-computed analysis results (optional)
            **kwargs: Strategy-specific parameters
            
        Returns:
            List of trading signals
        """
        pass
    
    @abstractmethod
    def get_required_analysis_modules(self) -> List[str]:
        """Get list of analysis modules required by this strategy."""
        pass
    
    @abstractmethod
    def validate_parameters(self, **kwargs) -> bool:
        """Validate strategy parameters."""
        pass
    
    @abstractmethod
    def get_risk_profile(self) -> Dict[str, Any]:
        """
        Get risk profile information for this strategy.
        
        Returns:
            Dictionary with risk metrics and characteristics
        """
        pass
    
    def get_supported_symbols(self) -> Optional[List[str]]:
        """
        Get list of supported symbols for this strategy.
        Return None if strategy supports all symbols.
        """
        return None
    
    def get_time_horizon(self) -> str:
        """
        Get typical time horizon for this strategy.
        Default implementation returns 'short_term'.
        """
        return 'short_term'
    
    def estimate_processing_time(self, num_articles: int) -> float:
        """
        Estimate processing time in seconds for given number of articles.
        Default implementation provides rough estimate.
        """
        return num_articles * 0.1  # 0.1 seconds per article
    
    def get_configuration_schema(self) -> Dict[str, Any]:
        """
        Get configuration schema for this strategy.
        Returns JSON schema describing configuration parameters.
        """
        return {
            'type': 'object',
            'properties': {
                'risk_tolerance': {
                    'type': 'number',
                    'minimum': 0,
                    'maximum': 1
                }
            }
        }


class IStrategyManager(ABC):
    """Interface for managing multiple strategies."""
    
    @abstractmethod
    def register_strategy(
        self, 
        strategy: IStrategy, 
        weight: float = 1.0,
        enabled: bool = True
    ) -> None:
        """
        Register a strategy with the manager.
        
        Args:
            strategy: Strategy instance to register
            weight: Weight for signal combination (0.0 to 1.0)
            enabled: Whether strategy is initially enabled
        """
        pass
    
    @abstractmethod
    def unregister_strategy(self, strategy_name: str) -> bool:
        """Remove a strategy from the manager."""
        pass
    
    @abstractmethod
    def enable_strategy(self, strategy_name: str) -> bool:
        """Enable a registered strategy."""
        pass
    
    @abstractmethod
    def disable_strategy(self, strategy_name: str) -> bool:
        """Disable a registered strategy."""
        pass
    
    @abstractmethod
    def generate_combined_signals(
        self, 
        symbol: str,
        articles: Optional[List[NewsArticle]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate signals from all enabled strategies and combine them.
        
        Args:
            symbol: Stock ticker symbol
            articles: Pre-fetched news articles
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with individual and combined signals
        """
        pass
    
    @abstractmethod
    def get_registered_strategies(self) -> Dict[str, Dict[str, Any]]:
        """
        Get information about all registered strategies.
        
        Returns:
            Dictionary mapping strategy names to strategy info
        """
        pass
    
    @abstractmethod
    def set_strategy_weight(self, strategy_name: str, weight: float) -> bool:
        """Set the weight for signal combination."""
        pass
    
    def get_strategy_performance(
        self, 
        strategy_name: str,
        time_period: Optional[timedelta] = None
    ) -> Dict[str, Any]:
        """
        Get performance metrics for a strategy.
        Default implementation returns empty metrics.
        """
        return {
            'total_signals': 0,
            'accuracy': 0.0,
            'avg_confidence': 0.0,
            'time_period': str(time_period) if time_period else 'all_time'
        }
    
    def optimize_strategy_weights(
        self,
        symbols: List[str],
        historical_data: Dict[str, Any]
    ) -> Dict[str, float]:
        """
        Optimize strategy weights based on historical performance.
        Default implementation returns equal weights.
        """
        strategies = self.get_registered_strategies()
        equal_weight = 1.0 / len(strategies) if strategies else 0.0
        return {name: equal_weight for name in strategies.keys()}


class ISignalFilter(ABC):
    """Interface for filtering trading signals."""
    
    @abstractmethod
    def filter_signals(
        self, 
        signals: List[TradingSignal],
        **kwargs
    ) -> List[TradingSignal]:
        """
        Filter trading signals based on criteria.
        
        Args:
            signals: List of signals to filter
            **kwargs: Filter-specific parameters
            
        Returns:
            Filtered list of signals
        """
        pass
    
    @abstractmethod
    def get_filter_name(self) -> str:
        """Return the name of this filter."""
        pass
    
    @abstractmethod
    def get_filter_criteria(self) -> Dict[str, Any]:
        """Get the criteria used by this filter."""
        pass


class ISignalCombiner(ABC):
    """Interface for combining signals from multiple strategies."""
    
    @abstractmethod
    def combine_signals(
        self,
        signals_by_strategy: Dict[str, List[TradingSignal]],
        strategy_weights: Dict[str, float]
    ) -> Optional[TradingSignal]:
        """
        Combine signals from multiple strategies into a single signal.
        
        Args:
            signals_by_strategy: Signals grouped by strategy name
            strategy_weights: Weights for each strategy
            
        Returns:
            Combined signal or None if combination not possible
        """
        pass
    
    @abstractmethod
    def get_combination_method(self) -> str:
        """Return the name of the combination method."""
        pass
    
    def validate_signals(
        self,
        signals_by_strategy: Dict[str, List[TradingSignal]]
    ) -> bool:
        """
        Validate signals before combination.
        Default implementation checks for non-empty signal lists.
        """
        return any(len(signals) > 0 for signals in signals_by_strategy.values())


class IBacktester(ABC):
    """Interface for strategy backtesting."""
    
    @abstractmethod
    def backtest_strategy(
        self,
        strategy: IStrategy,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Backtest a strategy over a time period.
        
        Args:
            strategy: Strategy to test
            symbol: Stock symbol to test on
            start_date: Start date for backtesting
            end_date: End date for backtesting
            **kwargs: Backtesting parameters
            
        Returns:
            Dictionary with backtesting results
        """
        pass
    
    @abstractmethod
    def compare_strategies(
        self,
        strategies: List[IStrategy],
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        **kwargs
    ) -> Dict[str, Dict[str, Any]]:
        """
        Compare multiple strategies over the same period.
        
        Args:
            strategies: List of strategies to compare
            symbol: Stock symbol to test on
            start_date: Start date for comparison
            end_date: End date for comparison
            **kwargs: Comparison parameters
            
        Returns:
            Dictionary mapping strategy names to their results
        """
        pass
    
    @abstractmethod
    def get_performance_metrics(
        self,
        backtest_results: Dict[str, Any]
    ) -> Dict[str, float]:
        """
        Calculate performance metrics from backtest results.
        
        Args:
            backtest_results: Results from backtest_strategy
            
        Returns:
            Dictionary of performance metrics
        """
        pass