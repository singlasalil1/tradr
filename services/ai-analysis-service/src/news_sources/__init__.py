"""
News sources module - Contains all news data source implementations.
"""

from .base import BaseNewsSource
from .factory import NewsSourceFactory
from .mock_source import MockNewsSource

__all__ = [
    'BaseNewsSource',
    'NewsSourceFactory',
    'MockNewsSource'
]