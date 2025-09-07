"""
HFT Strategy Configuration Generator

This module generates HFT bot strategy configurations based on news analysis results.
It bridges the gap between AI analysis and trading strategy execution.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from datetime import datetime
import yaml

from ..interfaces.base_types import TradingSignal, SignalType, TimeHorizon, AnalysisResult, SentimentResult


@dataclass
class HFTStrategyConfig:
    """Represents an HFT strategy configuration."""
    name: str
    broker: Dict[str, Any]
    settings: Dict[str, Any]
    indicators: Dict[str, Any]
    entry_rule: Dict[str, Any]
    exit_rule: Dict[str, Any]
    instruments: List[Dict[str, Any]]
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_yaml(self) -> str:
        """Convert configuration to YAML format."""
        config_dict = {
            'name': self.name,
            'broker': self.broker,
            'settings': self.settings,
            'indicators': self.indicators,
            'entry_rule': self.entry_rule,
            'exit_rule': self.exit_rule,
            'instruments': self.instruments
        }
        
        # Add metadata as comments in YAML
        yaml_str = f"# Generated on: {datetime.now().isoformat()}\n"
        if self.metadata.get('analysis_summary'):
            yaml_str += f"# Analysis Summary: {self.metadata['analysis_summary']}\n"
        if self.metadata.get('risk_level'):
            yaml_str += f"# Risk Level: {self.metadata['risk_level']}\n"
        yaml_str += "\n"
        
        yaml_str += yaml.dump(config_dict, default_flow_style=False, sort_keys=False)
        return yaml_str


class HFTConfigGenerator:
    """Generates HFT strategy configurations based on AI analysis results."""
    
    def __init__(self):
        """Initialize the configuration generator."""
        self.default_broker_config = {
            "type": "paper",
            "trading_mode": "paper",
            "initial_capital": 100000.0,
            "enable_real_orders": False,
            "max_daily_loss": 5000.0,
            "max_position_size": 10000.0
        }
    
    def generate_config(
        self, 
        symbol: str,
        analysis_results: Dict[str, AnalysisResult],
        trading_signals: List[TradingSignal],
        exchange: str = "NSE"
    ) -> HFTStrategyConfig:
        """
        Generate HFT strategy configuration based on analysis results.
        
        Args:
            symbol: Trading symbol (e.g., "AAPL", "RELIANCE")
            analysis_results: Dictionary of analysis results from different modules
            trading_signals: List of generated trading signals
            exchange: Exchange to trade on
            
        Returns:
            HFTStrategyConfig: Generated configuration
        """
        # Extract sentiment analysis if available
        sentiment_result = None
        for result in analysis_results.values():
            if isinstance(result, SentimentResult):
                sentiment_result = result
                break
        
        # Determine strategy type based on signals and sentiment
        strategy_name, strategy_type = self._determine_strategy_type(trading_signals, sentiment_result)
        
        # Generate indicators based on strategy type and time horizon
        indicators = self._generate_indicators(trading_signals, strategy_type)
        
        # Generate trading rules
        entry_rule, exit_rule = self._generate_trading_rules(trading_signals, sentiment_result)
        
        # Generate settings based on risk analysis
        settings = self._generate_settings(trading_signals, analysis_results)
        
        # Generate instruments configuration
        instruments = self._generate_instruments(symbol, trading_signals, exchange)
        
        # Create metadata
        metadata = self._generate_metadata(analysis_results, trading_signals)
        
        return HFTStrategyConfig(
            name=strategy_name,
            broker=self.default_broker_config.copy(),
            settings=settings,
            indicators=indicators,
            entry_rule=entry_rule,
            exit_rule=exit_rule,
            instruments=instruments,
            metadata=metadata
        )
    
    def _determine_strategy_type(
        self, 
        trading_signals: List[TradingSignal], 
        sentiment_result: Optional[SentimentResult]
    ) -> tuple[str, str]:
        """Determine the strategy type based on signals and sentiment."""
        if not trading_signals:
            return "Conservative Hold Strategy", "conservative"
        
        # Analyze signal patterns
        buy_signals = sum(1 for s in trading_signals if s.signal_type in [SignalType.BUY, SignalType.STRONG_BUY])
        sell_signals = sum(1 for s in trading_signals if s.signal_type in [SignalType.SELL, SignalType.STRONG_SELL])
        
        # Check time horizons
        short_term_signals = sum(1 for s in trading_signals if s.time_horizon == TimeHorizon.SHORT_TERM)
        
        # Determine strategy based on patterns
        if sentiment_result and abs(sentiment_result.sentiment_score) > 0.7:
            if sentiment_result.sentiment_score > 0:
                return "Bullish Momentum Strategy", "momentum"
            else:
                return "Bearish Reversal Strategy", "reversal"
        elif buy_signals > sell_signals and short_term_signals > len(trading_signals) / 2:
            return "Short-term Momentum Strategy", "momentum"
        elif sell_signals > buy_signals:
            return "Risk-off Strategy", "defensive"
        else:
            return "EMA Crossover Strategy", "crossover"
    
    def _generate_indicators(self, trading_signals: List[TradingSignal], strategy_type: str) -> Dict[str, Any]:
        """Generate indicators based on strategy type."""
        base_indicators = {
            "fast_ema": {
                "type": "EMA",
                "numeric_params": {"period": 9},
                "price_source": "CLOSE"
            },
            "slow_ema": {
                "type": "EMA",
                "numeric_params": {"period": 21},
                "price_source": "CLOSE"
            }
        }
        
        if strategy_type == "momentum":
            # Add RSI for momentum strategies
            base_indicators["rsi"] = {
                "type": "RSI",
                "numeric_params": {"period": 14},
                "price_source": "CLOSE"
            }
        elif strategy_type == "reversal":
            # Add MACD for reversal strategies
            base_indicators["macd"] = {
                "type": "MACD",
                "numeric_params": {"fast": 12, "slow": 26, "signal": 9},
                "price_source": "CLOSE"
            }
        
        return base_indicators
    
    def _generate_trading_rules(
        self, 
        trading_signals: List[TradingSignal], 
        sentiment_result: Optional[SentimentResult]
    ) -> tuple[Dict[str, Any], Dict[str, Any]]:
        """Generate entry and exit rules based on signals."""
        # Default crossover rules
        entry_rule = {
            "condition": {
                "operator": ">",
                "left": "fast_ema",
                "right": "slow_ema"
            }
        }
        
        exit_rule = {
            "condition": {
                "operator": "<",
                "left": "fast_ema", 
                "right": "slow_ema"
            }
        }
        
        # Modify based on sentiment if available
        if sentiment_result:
            if sentiment_result.sentiment_score < -0.5:
                # Bearish sentiment - more conservative entry
                entry_rule["condition"]["operator"] = ">>"  # Stronger crossover required
            elif sentiment_result.sentiment_score > 0.5:
                # Bullish sentiment - potentially more aggressive
                exit_rule["condition"]["operator"] = "<<"  # Hold longer before exit
        
        return entry_rule, exit_rule
    
    def _generate_settings(
        self, 
        trading_signals: List[TradingSignal], 
        analysis_results: Dict[str, AnalysisResult]
    ) -> Dict[str, Any]:
        """Generate strategy settings based on risk analysis."""
        # Calculate average risk score
        avg_risk = sum(s.risk_score for s in trading_signals) / len(trading_signals) if trading_signals else 0.5
        avg_confidence = sum(s.confidence for s in trading_signals) / len(trading_signals) if trading_signals else 0.5
        
        # Adjust settings based on risk and confidence
        if avg_risk > 0.7:  # High risk
            max_positions = 2
            risk_per_trade = 0.01
            default_quantity = 50
        elif avg_risk > 0.4:  # Medium risk
            max_positions = 3
            risk_per_trade = 0.015
            default_quantity = 75
        else:  # Low risk
            max_positions = 5
            risk_per_trade = 0.02
            default_quantity = 100
        
        # Adjust based on confidence
        if avg_confidence > 0.8:
            max_positions += 1
            default_quantity = int(default_quantity * 1.2)
        
        return {
            "max_open_positions": max_positions,
            "risk_per_trade": risk_per_trade,
            "default_quantity": default_quantity
        }
    
    def _generate_instruments(
        self, 
        symbol: str, 
        trading_signals: List[TradingSignal], 
        exchange: str
    ) -> List[Dict[str, Any]]:
        """Generate instruments configuration."""
        if not trading_signals:
            return [{
                "symbol": symbol,
                "exchange": exchange,
                "quantity": 10
            }]
        
        # Calculate quantity based on average confidence and expected return
        avg_confidence = sum(s.confidence for s in trading_signals) / len(trading_signals)
        avg_expected_return = sum(s.expected_return for s in trading_signals) / len(trading_signals)
        
        # Base quantity calculation
        base_quantity = 10
        if avg_confidence > 0.8 and avg_expected_return > 0.02:
            quantity = int(base_quantity * 1.5)
        elif avg_confidence > 0.6:
            quantity = base_quantity
        else:
            quantity = int(base_quantity * 0.7)
        
        return [{
            "symbol": symbol,
            "exchange": exchange,
            "quantity": max(1, quantity)
        }]
    
    def _generate_metadata(
        self, 
        analysis_results: Dict[str, AnalysisResult], 
        trading_signals: List[TradingSignal]
    ) -> Dict[str, Any]:
        """Generate metadata about the configuration."""
        metadata = {
            "generated_at": datetime.now().isoformat(),
            "analysis_modules": list(analysis_results.keys()),
            "total_signals": len(trading_signals),
            "analysis_summary": ""
        }
        
        if trading_signals:
            signal_types = [s.signal_type.value for s in trading_signals]
            avg_confidence = sum(s.confidence for s in trading_signals) / len(trading_signals)
            avg_risk = sum(s.risk_score for s in trading_signals) / len(trading_signals)
            
            metadata.update({
                "avg_confidence": round(avg_confidence, 3),
                "avg_risk_score": round(avg_risk, 3),
                "signal_distribution": {st: signal_types.count(st) for st in set(signal_types)},
                "risk_level": "high" if avg_risk > 0.7 else "medium" if avg_risk > 0.4 else "low"
            })
            
            # Generate summary
            dominant_signal = max(set(signal_types), key=signal_types.count)
            metadata["analysis_summary"] = (
                f"Generated from {len(analysis_results)} analysis modules. "
                f"Dominant signal: {dominant_signal}. "
                f"Confidence: {avg_confidence:.1%}, Risk: {avg_risk:.1%}"
            )
        
        return metadata


def generate_hft_config_from_analysis(
    symbol: str,
    analysis_results: Dict[str, AnalysisResult],
    trading_signals: List[TradingSignal],
    exchange: str = "NSE",
    output_path: Optional[str] = None
) -> str:
    """
    Convenience function to generate HFT configuration from analysis results.
    
    Args:
        symbol: Trading symbol
        analysis_results: Analysis results from AI bot
        trading_signals: Generated trading signals
        exchange: Exchange to trade on
        output_path: Optional path to save the configuration file
        
    Returns:
        str: Generated YAML configuration
    """
    generator = HFTConfigGenerator()
    config = generator.generate_config(symbol, analysis_results, trading_signals, exchange)
    yaml_config = config.to_yaml()
    
    if output_path:
        with open(output_path, 'w') as f:
            f.write(yaml_config)
    
    return yaml_config