"""
Analysis modules for processing and analyzing financial news.
"""

from .base import BaseAnalysisModule
from .sentiment import SentimentAnalysisModule

__all__ = [
    'BaseAnalysisModule',
    'SentimentAnalysisModule'
]