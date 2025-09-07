"""
HFT News Analysis System - A modular system for generating trading strategies from financial news.
"""

__version__ = "1.0.0"
__author__ = "HFT Analysis Team"

# Core imports for easy access
from .core.analyzer import NewsAnalyzer

__all__ = [
    'NewsAnalyzer'
]