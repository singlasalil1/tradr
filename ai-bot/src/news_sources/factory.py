"""
News source factory for creating and managing news source instances.
"""

import logging
from typing import Dict, Type, Any, List, Optional

from ..interfaces.news_source_interface import INewsSource
from .base import BaseNewsSource
from .mock_source import MockNewsSource

# Import real news sources
from .yahoo_finance import YahooFinanceSource
from .google_news import GoogleNewsSource

logger = logging.getLogger(__name__)


class NewsSourceFactory:
    """
    Factory class for creating news source instances.
    Supports registration of custom sources and provides a unified interface.
    """
    
    # Built-in news sources
    _BUILTIN_SOURCES: Dict[str, Type[BaseNewsSource]] = {
        'mock': MockNewsSource,
        'mock_news': MockNewsSource,
        'yahoo': YahooFinanceSource,
        'yahoo_finance': YahooFinanceSource,
        'google': GoogleNewsSource,
        'google_news': GoogleNewsSource,
    }
    
    # Registry for custom sources
    _custom_sources: Dict[str, Type[INewsSource]] = {}
    
    @classmethod
    def create_source(
        cls,
        source_type: str,
        config: Optional[Dict[str, Any]] = None
    ) -> INewsSource:
        """
        Create a news source instance.
        
        Args:
            source_type: Type of news source to create
            config: Optional configuration dictionary
            
        Returns:
            News source instance
            
        Raises:
            ValueError: If source type is unknown
            Exception: If source creation fails
        """
        source_type = source_type.lower().strip()
        
        logger.debug(f"Creating news source: {source_type}")
        
        # Check built-in sources first
        if source_type in cls._BUILTIN_SOURCES:
            source_class = cls._BUILTIN_SOURCES[source_type]
            try:
                source = source_class(config)
                logger.info(f"Created {source_type} news source successfully")
                return source
            except Exception as e:
                logger.error(f"Failed to create {source_type} source: {e}")
                raise
        
        # Check custom sources
        if source_type in cls._custom_sources:
            source_class = cls._custom_sources[source_type]
            try:
                source = source_class(config)
                logger.info(f"Created custom {source_type} news source successfully")
                return source
            except Exception as e:
                logger.error(f"Failed to create custom {source_type} source: {e}")
                raise
        
        # Source type not found
        available_sources = cls.get_available_sources()
        raise ValueError(
            f"Unknown news source type: '{source_type}'. "
            f"Available sources: {', '.join(available_sources)}"
        )
    
    @classmethod
    def register_custom_source(
        cls,
        source_name: str,
        source_class: Type[INewsSource]
    ) -> None:
        """
        Register a custom news source class.
        
        Args:
            source_name: Name for the custom source
            source_class: Class implementing INewsSource interface
            
        Raises:
            ValueError: If source class doesn't implement required interface
        """
        source_name = source_name.lower().strip()
        
        if not source_name:
            raise ValueError("Source name cannot be empty")
        
        # Validate that class implements INewsSource interface
        if not hasattr(source_class, 'get_source_name'):
            raise ValueError("Custom source must implement get_source_name method")
        
        if not hasattr(source_class, 'fetch_news'):
            raise ValueError("Custom source must implement fetch_news method")
        
        if not hasattr(source_class, 'is_available'):
            raise ValueError("Custom source must implement is_available method")
        
        cls._custom_sources[source_name] = source_class
        logger.info(f"Registered custom news source: {source_name}")
    
    @classmethod
    def unregister_custom_source(cls, source_name: str) -> bool:
        """
        Unregister a custom news source.
        
        Args:
            source_name: Name of the source to unregister
            
        Returns:
            True if source was unregistered, False if not found
        """
        source_name = source_name.lower().strip()
        
        if source_name in cls._custom_sources:
            del cls._custom_sources[source_name]
            logger.info(f"Unregistered custom news source: {source_name}")
            return True
        
        return False
    
    @classmethod
    def get_available_sources(cls) -> List[str]:
        """
        Get list of all available source types.
        
        Returns:
            List of available source type names
        """
        builtin = list(cls._BUILTIN_SOURCES.keys())
        custom = list(cls._custom_sources.keys())
        return sorted(builtin + custom)
    
    @classmethod
    def get_builtin_sources(cls) -> List[str]:
        """
        Get list of built-in source types.
        
        Returns:
            List of built-in source type names
        """
        return sorted(list(cls._BUILTIN_SOURCES.keys()))
    
    @classmethod
    def get_custom_sources(cls) -> List[str]:
        """
        Get list of custom source types.
        
        Returns:
            List of custom source type names
        """
        return sorted(list(cls._custom_sources.keys()))
    
    @classmethod
    def is_source_available(cls, source_type: str) -> bool:
        """
        Check if a source type is available.
        
        Args:
            source_type: Type of news source
            
        Returns:
            True if source type is available
        """
        source_type = source_type.lower().strip()
        return (source_type in cls._BUILTIN_SOURCES or 
                source_type in cls._custom_sources)
    
    @classmethod
    def get_source_info(cls, source_type: str) -> Dict[str, Any]:
        """
        Get information about a source type.
        
        Args:
            source_type: Type of news source
            
        Returns:
            Dictionary with source information
            
        Raises:
            ValueError: If source type is unknown
        """
        source_type = source_type.lower().strip()
        
        if not cls.is_source_available(source_type):
            raise ValueError(f"Unknown source type: {source_type}")
        
        # Get source class
        if source_type in cls._BUILTIN_SOURCES:
            source_class = cls._BUILTIN_SOURCES[source_type]
            source_category = "builtin"
        else:
            source_class = cls._custom_sources[source_type]
            source_category = "custom"
        
        try:
            # Create temporary instance to get info (without full config)
            temp_source = source_class()
            
            return {
                'name': source_type,
                'class_name': source_class.__name__,
                'category': source_category,
                'source_name': temp_source.get_source_name(),
                'available': temp_source.is_available(),
                'supported_parameters': temp_source.get_supported_parameters(),
                'rate_limits': temp_source.get_rate_limit(),
                'configuration_schema': temp_source.get_configuration_schema()
            }
            
        except Exception as e:
            logger.warning(f"Could not get full info for {source_type}: {e}")
            return {
                'name': source_type,
                'class_name': source_class.__name__,
                'category': source_category,
                'error': str(e)
            }
    
    @classmethod
    def create_multiple_sources(
        cls,
        source_configs: Dict[str, Dict[str, Any]]
    ) -> Dict[str, INewsSource]:
        """
        Create multiple news sources from configuration.
        
        Args:
            source_configs: Dictionary mapping source names to their configs
            
        Returns:
            Dictionary mapping source names to source instances
        """
        sources = {}
        
        for source_name, config in source_configs.items():
            try:
                source_type = config.get('type', source_name)
                source_config = config.get('config', {})
                
                source = cls.create_source(source_type, source_config)
                sources[source_name] = source
                
                logger.info(f"Created source '{source_name}' of type '{source_type}'")
                
            except Exception as e:
                logger.error(f"Failed to create source '{source_name}': {e}")
                # Continue creating other sources
                continue
        
        return sources
    
    @classmethod
    def validate_source_configs(
        cls,
        source_configs: Dict[str, Dict[str, Any]]
    ) -> Dict[str, List[str]]:
        """
        Validate multiple source configurations without creating instances.
        
        Args:
            source_configs: Dictionary mapping source names to their configs
            
        Returns:
            Dictionary mapping source names to validation error lists
        """
        validation_results = {}
        
        for source_name, config in source_configs.items():
            issues = []
            
            try:
                source_type = config.get('type', source_name)
                
                if not cls.is_source_available(source_type):
                    issues.append(f"Unknown source type: {source_type}")
                else:
                    # Create temporary instance for validation
                    source_config = config.get('config', {})
                    
                    if source_type in cls._BUILTIN_SOURCES:
                        source_class = cls._BUILTIN_SOURCES[source_type]
                    else:
                        source_class = cls._custom_sources[source_type]
                    
                    temp_source = source_class()
                    issues.extend(temp_source.validate_configuration(source_config))
                    
            except Exception as e:
                issues.append(f"Validation error: {e}")
            
            validation_results[source_name] = issues
        
        return validation_results
    
    @classmethod
    def get_factory_status(cls) -> Dict[str, Any]:
        """
        Get status information about the factory.
        
        Returns:
            Dictionary with factory status information
        """
        return {
            'builtin_sources_count': len(cls._BUILTIN_SOURCES),
            'custom_sources_count': len(cls._custom_sources),
            'total_sources': len(cls.get_available_sources()),
            'builtin_sources': cls.get_builtin_sources(),
            'custom_sources': cls.get_custom_sources()
        }