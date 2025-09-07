"""
Core interfaces for the HFT news analysis system.
"""

from .news_source_interface import INewsSource
from .analyzer_interface import IAnalyzer, IAnalysisModule
from .strategy_interface import IStrategy, ITradingSignal
from .config_interface import IConfigurable

__all__ = [
    'INewsSource',
    'IAnalyzer', 
    'IAnalysisModule',
    'IStrategy',
    'ITradingSignal',
    'IConfigurable'
]