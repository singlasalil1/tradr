"""
Main news analyzer implementation.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from ..interfaces.analyzer_interface import IAnalyzer, IAnalysisModule, ILLMProvider
from ..interfaces.news_source_interface import INewsSource
from ..interfaces.base_types import NewsArticle, AnalysisResult
from ..interfaces.config_interface import IConfigurable

logger = logging.getLogger(__name__)


class NewsAnalyzer(IAnalyzer, IConfigurable):
    """
    Main news analyzer that coordinates news sources and analysis modules.
    Implements the IAnalyzer interface with full functionality.
    """
    
    def __init__(
        self,
        llm_provider: Optional[ILLMProvider] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize the news analyzer.
        
        Args:
            llm_provider: Language model provider for analysis
            config: Configuration dictionary
        """
        self._llm_provider = llm_provider
        self._config = config or {}
        
        # Storage for sources and modules
        self._news_sources: Dict[str, INewsSource] = {}
        self._analysis_modules: Dict[str, IAnalysisModule] = {}
        
        # Analysis statistics
        self._stats = {
            'total_analyses': 0,
            'successful_analyses': 0,
            'failed_analyses': 0,
            'last_analysis_time': None
        }
        
        logger.info("NewsAnalyzer initialized successfully")
    
    # IAnalyzer implementation
    def add_news_source(self, name: str, source: INewsSource) -> None:
        """Register a news source with the analyzer."""
        if not name or not name.strip():
            raise ValueError("News source name cannot be empty")
        
        if not source:
            raise ValueError("News source cannot be None")
        
        name = name.lower().strip()
        self._news_sources[name] = source
        
        logger.info(f"Registered news source: {name} ({source.get_source_name()})")
    
    def remove_news_source(self, name: str) -> bool:
        """Remove a news source from the analyzer."""
        name = name.lower().strip()
        
        if name in self._news_sources:
            removed_source = self._news_sources.pop(name)
            logger.info(f"Removed news source: {name} ({removed_source.get_source_name()})")
            return True
        
        logger.warning(f"News source not found for removal: {name}")
        return False
    
    def add_analysis_module(self, module: IAnalysisModule) -> None:
        """Register an analysis module with the analyzer."""
        if not module:
            raise ValueError("Analysis module cannot be None")
        
        module_name = module.get_module_name()
        self._analysis_modules[module_name] = module
        
        logger.info(f"Registered analysis module: {module_name}")
    
    def remove_analysis_module(self, module_name: str) -> bool:
        """Remove an analysis module from the analyzer."""
        if module_name in self._analysis_modules:
            self._analysis_modules.pop(module_name)
            logger.info(f"Removed analysis module: {module_name}")
            return True
        
        logger.warning(f"Analysis module not found for removal: {module_name}")
        return False
    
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
        if not symbol or not symbol.strip():
            raise ValueError("Symbol cannot be empty")
        
        # Determine which sources to use
        if sources is None:
            sources_to_use = list(self._news_sources.keys())
        else:
            sources_to_use = [s.lower().strip() for s in sources]
            
            # Validate requested sources exist
            unknown_sources = set(sources_to_use) - set(self._news_sources.keys())
            if unknown_sources:
                raise ValueError(f"Unknown news sources: {', '.join(unknown_sources)}")
        
        logger.info(f"Fetching news for {symbol} from {len(sources_to_use)} sources")
        
        # Fetch from each source
        results = {}
        for source_name in sources_to_use:
            try:
                source = self._news_sources[source_name]
                
                if not source.is_available():
                    logger.warning(f"Source {source_name} is not available, skipping")
                    results[source_name] = []
                    continue
                
                articles = source.fetch_news(symbol, **kwargs)
                results[source_name] = articles
                
                logger.debug(f"Fetched {len(articles)} articles from {source_name}")
                
            except Exception as e:
                logger.error(f"Error fetching from {source_name}: {e}")
                results[source_name] = []
        
        total_articles = sum(len(articles) for articles in results.values())
        logger.info(f"Total articles fetched for {symbol}: {total_articles}")
        
        return results
    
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
        if not symbol or not symbol.strip():
            raise ValueError("Symbol cannot be empty")
        
        start_time = datetime.now()
        
        try:
            # Fetch articles if not provided
            if articles is None:
                logger.debug(f"Fetching articles for {symbol} analysis")
                news_results = self.fetch_news(symbol, **kwargs)
                
                # Combine articles from all sources
                articles = []
                for source_articles in news_results.values():
                    articles.extend(source_articles)
                
                if not articles:
                    logger.warning(f"No articles found for {symbol}")
                    return {}
            
            # Determine which modules to use
            if modules is None:
                modules_to_use = list(self._analysis_modules.keys())
            else:
                modules_to_use = modules
                
                # Validate requested modules exist
                unknown_modules = set(modules_to_use) - set(self._analysis_modules.keys())
                if unknown_modules:
                    raise ValueError(f"Unknown analysis modules: {', '.join(unknown_modules)}")
            
            logger.info(f"Analyzing {len(articles)} articles for {symbol} with {len(modules_to_use)} modules")
            
            # Run analysis with each module
            results = {}
            for module_name in modules_to_use:
                try:
                    module = self._analysis_modules[module_name]
                    
                    # Check if module is healthy
                    if hasattr(module, 'is_healthy') and not module.is_healthy():
                        logger.warning(f"Module {module_name} is not healthy, skipping")
                        continue
                    
                    # Run analysis
                    result = module.analyze(articles, symbol, **kwargs)
                    results[module_name] = result
                    
                    logger.debug(f"Completed analysis with {module_name}")
                    
                except Exception as e:
                    logger.error(f"Error in module {module_name}: {e}")
                    # Continue with other modules
                    continue
            
            # Update statistics
            self._update_analysis_stats(True, start_time)
            
            logger.info(f"Analysis completed for {symbol} with {len(results)} successful modules")
            return results
            
        except Exception as e:
            self._update_analysis_stats(False, start_time)
            logger.error(f"Analysis failed for {symbol}: {e}")
            raise
    
    def get_available_sources(self) -> List[str]:
        """Get list of available news source names."""
        return list(self._news_sources.keys())
    
    def get_available_modules(self) -> List[str]:
        """Get list of available analysis module names."""
        return list(self._analysis_modules.keys())
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get system status information."""
        # Check source availability
        available_sources = 0
        for source in self._news_sources.values():
            if source.is_available():
                available_sources += 1
        
        # Check module health
        healthy_modules = 0
        for module in self._analysis_modules.values():
            if hasattr(module, 'is_healthy') and module.is_healthy():
                healthy_modules += 1
            elif not hasattr(module, 'is_healthy'):
                healthy_modules += 1  # Assume healthy if no health check
        
        # Determine overall health
        sources_healthy = available_sources >= len(self._news_sources) * 0.5  # At least 50% available
        modules_healthy = healthy_modules >= len(self._analysis_modules) * 0.8  # At least 80% healthy
        llm_healthy = self._llm_provider.is_available() if self._llm_provider else True  # True if no LLM needed
        
        overall_status = "healthy" if (sources_healthy and modules_healthy and llm_healthy) else "degraded"
        
        return {
            'status': overall_status,
            'llm_provider': {
                'name': self._llm_provider.get_provider_name() if self._llm_provider else 'None',
                'available': llm_healthy
            },
            'news_sources': {
                'total': len(self._news_sources),
                'available': available_sources,
                'names': list(self._news_sources.keys())
            },
            'analysis_modules': {
                'total': len(self._analysis_modules),
                'healthy': healthy_modules,
                'names': list(self._analysis_modules.keys())
            },
            'statistics': self._stats.copy(),
            'last_check': datetime.now().isoformat()
        }
    
    # IConfigurable implementation
    def configure(self, config: Dict[str, Any]) -> None:
        """Configure the analyzer."""
        self._config.update(config)
        logger.info("NewsAnalyzer configuration updated")
    
    def get_configuration(self) -> Dict[str, Any]:
        """Get current configuration."""
        return self._config.copy()
    
    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        """Validate configuration and return list of issues."""
        issues = []
        
        # Basic validation
        if 'max_articles_per_analysis' in config:
            max_articles = config['max_articles_per_analysis']
            if max_articles <= 0:
                issues.append("Max articles per analysis must be positive")
        
        return issues
    
    # Additional utility methods
    def analyze_single_source(
        self,
        symbol: str,
        source_name: str,
        modules: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, AnalysisResult]:
        """
        Analyze news from a single source.
        
        Args:
            symbol: Stock ticker symbol
            source_name: Name of the news source to use
            modules: List of module names to use (None for all)
            **kwargs: Additional parameters
            
        Returns:
            Dictionary mapping module names to analysis results
        """
        source_name = source_name.lower().strip()
        
        if source_name not in self._news_sources:
            raise ValueError(f"News source not found: {source_name}")
        
        # Fetch articles from single source
        news_results = self.fetch_news(symbol, sources=[source_name], **kwargs)
        articles = news_results.get(source_name, [])
        
        if not articles:
            logger.warning(f"No articles found from {source_name} for {symbol}")
            return {}
        
        # Run analysis
        return self.analyze_news(symbol, articles, modules, **kwargs)
    
    def get_analysis_summary(
        self,
        analysis_results: Dict[str, AnalysisResult]
    ) -> Dict[str, Any]:
        """
        Generate summary of analysis results.
        
        Args:
            analysis_results: Results from analyze_news
            
        Returns:
            Summary dictionary
        """
        if not analysis_results:
            return {'status': 'no_results', 'modules_run': 0}
        
        summary = {
            'status': 'completed',
            'modules_run': len(analysis_results),
            'successful_modules': [],
            'failed_modules': [],
            'average_confidence': 0.0,
            'total_processing_time_ms': 0.0
        }
        
        total_confidence = 0.0
        successful_count = 0
        
        for module_name, result in analysis_results.items():
            if hasattr(result, 'metadata') and 'error' in result.metadata:
                summary['failed_modules'].append(module_name)
            else:
                summary['successful_modules'].append(module_name)
                total_confidence += result.confidence
                successful_count += 1
            
            summary['total_processing_time_ms'] += result.processing_time_ms
        
        if successful_count > 0:
            summary['average_confidence'] = total_confidence / successful_count
        
        return summary
    
    def _update_analysis_stats(self, success: bool, start_time: datetime) -> None:
        """Update analysis statistics."""
        self._stats['total_analyses'] += 1
        self._stats['last_analysis_time'] = start_time
        
        if success:
            self._stats['successful_analyses'] += 1
        else:
            self._stats['failed_analyses'] += 1
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for the analyzer."""
        total = self._stats['total_analyses']
        success_rate = (self._stats['successful_analyses'] / total * 100) if total > 0 else 0
        
        return {
            'total_analyses': total,
            'success_rate_percent': round(success_rate, 2),
            'failed_analyses': self._stats['failed_analyses'],
            'last_analysis_time': self._stats['last_analysis_time'].isoformat() if self._stats['last_analysis_time'] else None,
            'registered_sources': len(self._news_sources),
            'registered_modules': len(self._analysis_modules)
        }
    
    def reset_statistics(self) -> None:
        """Reset analysis statistics."""
        self._stats = {
            'total_analyses': 0,
            'successful_analyses': 0,
            'failed_analyses': 0,
            'last_analysis_time': None
        }
        logger.info("Analysis statistics reset")
    
    def __str__(self) -> str:
        """String representation."""
        return (
            f"NewsAnalyzer("
            f"sources={len(self._news_sources)}, "
            f"modules={len(self._analysis_modules)}, "
            f"analyses={self._stats['total_analyses']})"
        )