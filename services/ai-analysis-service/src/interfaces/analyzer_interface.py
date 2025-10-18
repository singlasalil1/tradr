"""
Analyzer interface definitions.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Type
from datetime import datetime

from .base_types import NewsArticle, AnalysisResult
from .news_source_interface import INewsSource


class IAnalysisModule(ABC):
    """Interface for analysis modules."""
    
    @abstractmethod
    def get_module_name(self) -> str:
        """Return the name of this analysis module."""
        pass
    
    @abstractmethod
    def analyze(
        self, 
        articles: List[NewsArticle], 
        symbol: str,
        **kwargs
    ) -> AnalysisResult:
        """
        Analyze news articles and return results.
        
        Args:
            articles: List of news articles to analyze
            symbol: Stock ticker symbol
            **kwargs: Additional analysis parameters
            
        Returns:
            Analysis result object
        """
        pass
    
    @abstractmethod
    def get_required_parameters(self) -> List[str]:
        """Get list of required parameters for analysis."""
        pass
    
    @abstractmethod
    def get_supported_result_types(self) -> List[Type[AnalysisResult]]:
        """Get list of supported result types this module can produce."""
        pass
    
    def validate_input(self, articles: List[NewsArticle], symbol: str) -> bool:
        """
        Validate input data before analysis.
        Default implementation checks for non-empty articles list.
        """
        return len(articles) > 0 and symbol.strip() != ""
    
    def get_processing_requirements(self) -> Dict[str, Any]:
        """
        Get processing requirements for this module.
        Returns dictionary with requirements like memory, time, etc.
        """
        return {
            'max_articles': 100,
            'estimated_time_ms': 1000,
            'memory_mb': 50
        }


class IAnalyzer(ABC):
    """Interface for news analyzers."""
    
    @abstractmethod
    def add_news_source(self, name: str, source: INewsSource) -> None:
        """Register a news source with the analyzer."""
        pass
    
    @abstractmethod
    def remove_news_source(self, name: str) -> bool:
        """Remove a news source from the analyzer."""
        pass
    
    @abstractmethod
    def add_analysis_module(self, module: IAnalysisModule) -> None:
        """Register an analysis module with the analyzer."""
        pass
    
    @abstractmethod
    def remove_analysis_module(self, module_name: str) -> bool:
        """Remove an analysis module from the analyzer."""
        pass
    
    @abstractmethod
    def fetch_news(
        self, 
        symbol: str, 
        sources: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, List[NewsArticle]]:
        """
        Fetch news from specified or all sources.
        
        Args:
            symbol: Stock ticker symbol
            sources: List of source names to use (None for all)
            **kwargs: Additional parameters for news fetching
            
        Returns:
            Dictionary mapping source names to article lists
        """
        pass
    
    @abstractmethod
    def analyze_news(
        self, 
        symbol: str,
        articles: Optional[List[NewsArticle]] = None,
        modules: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, AnalysisResult]:
        """
        Analyze news using specified or all modules.
        
        Args:
            symbol: Stock ticker symbol
            articles: Pre-fetched articles (None to fetch automatically)
            modules: List of module names to use (None for all)
            **kwargs: Additional parameters for analysis
            
        Returns:
            Dictionary mapping module names to analysis results
        """
        pass
    
    @abstractmethod
    def get_available_sources(self) -> List[str]:
        """Get list of available news source names."""
        pass
    
    @abstractmethod
    def get_available_modules(self) -> List[str]:
        """Get list of available analysis module names."""
        pass
    
    def analyze_single_article(
        self,
        article: NewsArticle,
        symbol: str,
        modules: Optional[List[str]] = None
    ) -> Dict[str, AnalysisResult]:
        """
        Analyze a single article with specified modules.
        Default implementation wraps article in list and calls analyze_news.
        """
        return self.analyze_news(symbol, [article], modules)
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Get system status information.
        Returns status of sources, modules, and overall health.
        """
        return {
            'sources_available': len(self.get_available_sources()),
            'modules_available': len(self.get_available_modules()),
            'status': 'healthy'
        }


class ILLMProvider(ABC):
    """Interface for Language Model providers."""
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """Return the name of the LLM provider."""
        pass
    
    @abstractmethod
    def generate_response(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> str:
        """
        Generate a response using the LLM.
        
        Args:
            prompt: Input prompt for the model
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            **kwargs: Provider-specific parameters
            
        Returns:
            Generated response text
        """
        pass
    
    @abstractmethod
    def generate_structured_response(
        self,
        prompt: str,
        response_schema: Dict[str, Any],
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a structured response (JSON) using the LLM.
        
        Args:
            prompt: Input prompt for the model
            response_schema: Expected response schema
            **kwargs: Provider-specific parameters
            
        Returns:
            Structured response as dictionary
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the LLM provider is currently available."""
        pass
    
    @abstractmethod
    def get_rate_limits(self) -> Dict[str, Any]:
        """Get rate limiting information for this provider."""
        pass
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for given text.
        Default implementation uses rough approximation.
        """
        return len(text.split()) * 1.3  # Rough estimate
    
    def validate_prompt(self, prompt: str) -> bool:
        """
        Validate if prompt is suitable for this provider.
        Default implementation checks basic length constraints.
        """
        token_count = self.estimate_tokens(prompt)
        return token_count <= self.get_max_context_length()
    
    def get_max_context_length(self) -> int:
        """
        Get maximum context length for this provider.
        Default implementation returns conservative estimate.
        """
        return 4000  # Conservative default


class IAnalysisCache(ABC):
    """Interface for analysis result caching."""
    
    @abstractmethod
    def get_result(
        self, 
        key: str, 
        result_type: Type[AnalysisResult]
    ) -> Optional[AnalysisResult]:
        """Retrieve cached analysis result."""
        pass
    
    @abstractmethod
    def store_result(
        self,
        key: str,
        result: AnalysisResult,
        ttl_seconds: int = 300
    ) -> None:
        """Store analysis result in cache."""
        pass
    
    @abstractmethod
    def invalidate(self, pattern: Optional[str] = None) -> None:
        """Invalidate cached results."""
        pass
    
    @abstractmethod
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        pass
    
    def generate_cache_key(
        self,
        module_name: str,
        symbol: str,
        articles_hash: str
    ) -> str:
        """
        Generate cache key for analysis result.
        Default implementation creates a standardized key.
        """
        return f"{module_name}:{symbol}:{articles_hash}"