"""
Base analysis module providing common functionality for all analysis modules.
"""

import logging
import time
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Type
from datetime import datetime

from ..interfaces.analyzer_interface import IAnalysisModule, ILLMProvider
from ..interfaces.base_types import NewsArticle, AnalysisResult
from ..interfaces.config_interface import IConfigurable

logger = logging.getLogger(__name__)


class BaseAnalysisModule(IAnalysisModule, IConfigurable):
    """
    Abstract base class for analysis modules with common functionality.
    Implements IAnalysisModule and IConfigurable interfaces.
    """
    
    def __init__(
        self,
        llm_provider: Optional[ILLMProvider] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize base analysis module.
        
        Args:
            llm_provider: Language model provider instance
            config: Configuration dictionary
        """
        self._llm_provider = llm_provider
        self._config = config or {}
        self._is_configured = False
        self._processing_stats = {
            'total_analyses': 0,
            'total_processing_time_ms': 0.0,
            'average_processing_time_ms': 0.0,
            'last_analysis_time': None
        }
        
        # Configure if config provided
        if self._config:
            self.configure(self._config)
    
    # IAnalysisModule implementation
    def validate_input(self, articles: List[NewsArticle], symbol: str) -> bool:
        """Validate input data before analysis."""
        if not articles:
            logger.warning(f"No articles provided for analysis of {symbol}")
            return False
        
        if not symbol or not symbol.strip():
            logger.warning("No symbol provided for analysis")
            return False
        
        # Check article quality
        valid_articles = 0
        for article in articles:
            if article.title and article.content:
                valid_articles += 1
        
        if valid_articles == 0:
            logger.warning(f"No valid articles found for {symbol}")
            return False
        
        return True
    
    def get_processing_requirements(self) -> Dict[str, Any]:
        """Get processing requirements for this module."""
        return {
            'max_articles': self._config.get('max_articles', 100),
            'estimated_time_ms': self._config.get('estimated_time_ms', 1000),
            'memory_mb': self._config.get('memory_mb', 50),
            'requires_llm': self._requires_llm(),
            'requires_internet': self._requires_internet()
        }
    
    # IConfigurable implementation
    def configure(self, config: Dict[str, Any]) -> None:
        """Configure the analysis module."""
        try:
            self._config.update(config)
            self._apply_configuration()
            self._is_configured = True
            logger.info(f"Configured {self.get_module_name()} analysis module")
        except Exception as e:
            logger.error(f"Failed to configure {self.get_module_name()}: {e}")
            raise
    
    def get_configuration(self) -> Dict[str, Any]:
        """Get current configuration."""
        return self._config.copy()
    
    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        """Validate configuration and return list of issues."""
        issues = []
        
        # Common validation
        if 'confidence_threshold' in config:
            threshold = config['confidence_threshold']
            if not 0 <= threshold <= 1:
                issues.append("Confidence threshold must be between 0 and 1")
        
        if 'max_articles' in config:
            max_articles = config['max_articles']
            if max_articles <= 0:
                issues.append("Max articles must be positive")
        
        # Module-specific validation
        issues.extend(self._validate_module_specific_config(config))
        
        return issues
    
    def get_configuration_schema(self) -> Dict[str, Any]:
        """Get JSON schema for configuration validation."""
        base_schema = {
            'type': 'object',
            'properties': {
                'confidence_threshold': {
                    'type': 'number',
                    'minimum': 0.0,
                    'maximum': 1.0,
                    'description': 'Minimum confidence threshold for results'
                },
                'max_articles': {
                    'type': 'integer',
                    'minimum': 1,
                    'maximum': 1000,
                    'description': 'Maximum number of articles to process'
                },
                'timeout_seconds': {
                    'type': 'number',
                    'minimum': 1,
                    'maximum': 300,
                    'description': 'Analysis timeout in seconds'
                }
            }
        }
        
        # Merge with module-specific schema
        module_schema = self._get_module_specific_schema()
        if module_schema and 'properties' in module_schema:
            base_schema['properties'].update(module_schema['properties'])
        
        return base_schema
    
    # Template method for analysis
    def analyze(
        self, 
        articles: List[NewsArticle], 
        symbol: str,
        **kwargs
    ) -> AnalysisResult:
        """
        Main analysis method with timing and error handling.
        
        Args:
            articles: List of news articles to analyze
            symbol: Stock ticker symbol
            **kwargs: Additional analysis parameters
            
        Returns:
            Analysis result object
        """
        start_time = time.time()
        
        try:
            logger.debug(f"Starting {self.get_module_name()} analysis for {symbol}")
            
            # Validate input
            if not self.validate_input(articles, symbol):
                return self._create_error_result(
                    "Input validation failed",
                    start_time
                )
            
            # Preprocess articles
            processed_articles = self._preprocess_articles(articles)
            
            # Perform actual analysis
            result = self._perform_analysis(processed_articles, symbol, **kwargs)
            
            # Post-process result
            result = self._postprocess_result(result, articles, symbol)
            
            # Update statistics
            processing_time_ms = (time.time() - start_time) * 1000
            self._update_processing_stats(processing_time_ms)
            
            logger.debug(
                f"Completed {self.get_module_name()} analysis for {symbol} "
                f"in {processing_time_ms:.1f}ms"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Analysis failed for {symbol}: {e}")
            return self._create_error_result(str(e), start_time)
    
    # Abstract methods for subclasses
    @abstractmethod
    def _perform_analysis(
        self,
        articles: List[NewsArticle],
        symbol: str,
        **kwargs
    ) -> AnalysisResult:
        """
        Perform the actual analysis logic.
        This is where subclasses implement their specific analysis.
        """
        pass
    
    # Protected methods for subclasses
    def _preprocess_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """
        Preprocess articles before analysis.
        Default implementation filters by max_articles and sorts by date.
        """
        max_articles = self._config.get('max_articles', 100)
        
        # Sort by publication date (newest first)
        sorted_articles = sorted(
            articles, 
            key=lambda a: a.published_date, 
            reverse=True
        )
        
        # Limit number of articles
        return sorted_articles[:max_articles]
    
    def _postprocess_result(
        self,
        result: AnalysisResult,
        original_articles: List[NewsArticle],
        symbol: str
    ) -> AnalysisResult:
        """
        Post-process analysis result.
        Default implementation adds metadata about articles processed.
        """
        if hasattr(result, 'metadata'):
            result.metadata.update({
                'articles_processed': len(original_articles),
                'symbol_analyzed': symbol,
                'module_version': self._get_module_version()
            })
        
        return result
    
    def _create_error_result(
        self,
        error_message: str,
        start_time: float
    ) -> AnalysisResult:
        """Create an error result object."""
        processing_time_ms = (time.time() - start_time) * 1000
        
        return AnalysisResult(
            module_name=self.get_module_name(),
            timestamp=datetime.now(),
            confidence=0.0,
            processing_time_ms=processing_time_ms,
            metadata={
                'error': error_message,
                'status': 'failed'
            }
        )
    
    def _update_processing_stats(self, processing_time_ms: float) -> None:
        """Update processing statistics."""
        self._processing_stats['total_analyses'] += 1
        self._processing_stats['total_processing_time_ms'] += processing_time_ms
        self._processing_stats['last_analysis_time'] = datetime.now()
        
        # Calculate average
        total_time = self._processing_stats['total_processing_time_ms']
        total_analyses = self._processing_stats['total_analyses']
        self._processing_stats['average_processing_time_ms'] = total_time / total_analyses
    
    def _validate_module_specific_config(self, config: Dict[str, Any]) -> List[str]:
        """Validate module-specific configuration. Override in subclasses."""
        return []
    
    def _get_module_specific_schema(self) -> Optional[Dict[str, Any]]:
        """Get module-specific configuration schema. Override in subclasses."""
        return None
    
    def _apply_configuration(self) -> None:
        """Apply configuration settings. Override in subclasses."""
        # Set common configuration
        self._confidence_threshold = self._config.get('confidence_threshold', 0.5)
        self._max_articles = self._config.get('max_articles', 100)
        self._timeout_seconds = self._config.get('timeout_seconds', 60)
    
    def _requires_llm(self) -> bool:
        """Check if this module requires LLM provider. Override in subclasses."""
        return True
    
    def _requires_internet(self) -> bool:
        """Check if this module requires internet access. Override in subclasses."""
        return False
    
    def _get_module_version(self) -> str:
        """Get module version. Override in subclasses."""
        return "1.0.0"
    
    def _prepare_llm_prompt(
        self,
        articles: List[NewsArticle],
        symbol: str,
        **kwargs
    ) -> str:
        """
        Prepare prompt for LLM analysis.
        Default implementation creates basic prompt.
        Override in subclasses for specific prompts.
        """
        articles_text = "\n\n".join([
            f"Title: {article.title}\nContent: {article.content[:500]}...\nSource: {article.source}"
            for article in articles[:5]  # Limit to first 5 articles
        ])
        
        return f"Analyze these news articles for {symbol}:\n\n{articles_text}"
    
    def _extract_structured_data(
        self,
        llm_response: str,
        expected_fields: List[str]
    ) -> Dict[str, Any]:
        """
        Extract structured data from LLM response.
        Default implementation attempts JSON parsing.
        Override in subclasses for specific extraction logic.
        """
        try:
            import json
            return json.loads(llm_response)
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"Failed to parse LLM response as JSON: {e}")
            # Return default structure
            return {field: None for field in expected_fields}
    
    # Public utility methods
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics for this module."""
        return self._processing_stats.copy()
    
    def reset_processing_stats(self) -> None:
        """Reset processing statistics."""
        self._processing_stats = {
            'total_analyses': 0,
            'total_processing_time_ms': 0.0,
            'average_processing_time_ms': 0.0,
            'last_analysis_time': None
        }
    
    def is_healthy(self) -> bool:
        """Check if the module is in a healthy state."""
        if self._requires_llm() and not self._llm_provider:
            return False
        
        if self._requires_llm() and self._llm_provider and not self._llm_provider.is_available():
            return False
        
        return True
    
    def __str__(self) -> str:
        """String representation of analysis module."""
        return f"{self.get_module_name()}(configured={self._is_configured}, healthy={self.is_healthy()})"
    
    def __repr__(self) -> str:
        """Detailed string representation."""
        return (
            f"{self.__class__.__name__}("
            f"module_name='{self.get_module_name()}', "
            f"configured={self._is_configured}, "
            f"healthy={self.is_healthy()}, "
            f"analyses_performed={self._processing_stats['total_analyses']})"
        )