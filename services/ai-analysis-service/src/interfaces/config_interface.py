"""
Configuration interface definitions.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from pathlib import Path


class IConfigurable(ABC):
    """Interface for configurable components."""
    
    @abstractmethod
    def configure(self, config: Dict[str, Any]) -> None:
        """
        Configure the component with provided settings.
        
        Args:
            config: Configuration dictionary
        """
        pass
    
    @abstractmethod
    def get_configuration(self) -> Dict[str, Any]:
        """
        Get current configuration of the component.
        
        Returns:
            Current configuration dictionary
        """
        pass
    
    @abstractmethod
    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        """
        Validate configuration and return list of issues.
        
        Args:
            config: Configuration to validate
            
        Returns:
            List of validation error messages (empty if valid)
        """
        pass
    
    def get_configuration_schema(self) -> Dict[str, Any]:
        """
        Get JSON schema for configuration validation.
        Default implementation returns empty schema.
        """
        return {'type': 'object', 'properties': {}}
    
    def reset_to_defaults(self) -> None:
        """
        Reset configuration to default values.
        Default implementation does nothing.
        """
        pass


class IConfigManager(ABC):
    """Interface for configuration management."""
    
    @abstractmethod
    def load_config(self, config_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Load configuration from file.
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            Loaded configuration dictionary
        """
        pass
    
    @abstractmethod
    def save_config(
        self, 
        config: Dict[str, Any], 
        config_path: Union[str, Path]
    ) -> None:
        """
        Save configuration to file.
        
        Args:
            config: Configuration dictionary to save
            config_path: Path where to save configuration
        """
        pass
    
    @abstractmethod
    def get_config_value(
        self, 
        key: str, 
        default: Any = None,
        config_section: Optional[str] = None
    ) -> Any:
        """
        Get a configuration value by key.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            config_section: Optional section name for nested configs
            
        Returns:
            Configuration value
        """
        pass
    
    @abstractmethod
    def set_config_value(
        self,
        key: str,
        value: Any,
        config_section: Optional[str] = None
    ) -> None:
        """
        Set a configuration value.
        
        Args:
            key: Configuration key
            value: Value to set
            config_section: Optional section name for nested configs
        """
        pass
    
    @abstractmethod
    def validate_all_configs(self) -> Dict[str, List[str]]:
        """
        Validate all configuration sections.
        
        Returns:
            Dictionary mapping section names to validation errors
        """
        pass
    
    def merge_configs(
        self, 
        base_config: Dict[str, Any], 
        override_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Merge two configuration dictionaries.
        Default implementation performs deep merge.
        """
        import copy
        result = copy.deepcopy(base_config)
        
        def _deep_merge(base: dict, override: dict) -> dict:
            for key, value in override.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    base[key] = _deep_merge(base[key], value)
                else:
                    base[key] = value
            return base
        
        return _deep_merge(result, override_config)
    
    def get_environment_overrides(self) -> Dict[str, Any]:
        """
        Get configuration overrides from environment variables.
        Default implementation returns empty dictionary.
        """
        return {}


class ISecretManager(ABC):
    """Interface for managing sensitive configuration like API keys."""
    
    @abstractmethod
    def get_secret(self, secret_name: str) -> Optional[str]:
        """
        Retrieve a secret value.
        
        Args:
            secret_name: Name of the secret
            
        Returns:
            Secret value or None if not found
        """
        pass
    
    @abstractmethod
    def set_secret(self, secret_name: str, secret_value: str) -> None:
        """
        Store a secret value.
        
        Args:
            secret_name: Name of the secret
            secret_value: Secret value to store
        """
        pass
    
    @abstractmethod
    def delete_secret(self, secret_name: str) -> bool:
        """
        Delete a secret.
        
        Args:
            secret_name: Name of the secret to delete
            
        Returns:
            True if secret was deleted, False if not found
        """
        pass
    
    @abstractmethod
    def list_secrets(self) -> List[str]:
        """
        Get list of available secret names.
        
        Returns:
            List of secret names (not values)
        """
        pass
    
    @abstractmethod
    def is_encrypted(self) -> bool:
        """
        Check if secrets are stored encrypted.
        
        Returns:
            True if secrets are encrypted at rest
        """
        pass


class IConfigValidator(ABC):
    """Interface for configuration validation."""
    
    @abstractmethod
    def validate_section(
        self, 
        section_name: str, 
        config: Dict[str, Any]
    ) -> List[str]:
        """
        Validate a configuration section.
        
        Args:
            section_name: Name of the configuration section
            config: Configuration dictionary for the section
            
        Returns:
            List of validation error messages
        """
        pass
    
    @abstractmethod
    def get_section_schema(self, section_name: str) -> Dict[str, Any]:
        """
        Get JSON schema for a configuration section.
        
        Args:
            section_name: Name of the configuration section
            
        Returns:
            JSON schema dictionary
        """
        pass
    
    @abstractmethod
    def get_supported_sections(self) -> List[str]:
        """
        Get list of supported configuration sections.
        
        Returns:
            List of section names this validator supports
        """
        pass
    
    def validate_type(self, value: Any, expected_type: type) -> bool:
        """
        Validate if value matches expected type.
        
        Args:
            value: Value to validate
            expected_type: Expected Python type
            
        Returns:
            True if value matches expected type
        """
        return isinstance(value, expected_type)
    
    def validate_range(
        self, 
        value: Union[int, float], 
        min_val: Optional[Union[int, float]] = None,
        max_val: Optional[Union[int, float]] = None
    ) -> bool:
        """
        Validate if numeric value is within specified range.
        
        Args:
            value: Numeric value to validate
            min_val: Minimum allowed value (inclusive)
            max_val: Maximum allowed value (inclusive)
            
        Returns:
            True if value is within range
        """
        if min_val is not None and value < min_val:
            return False
        if max_val is not None and value > max_val:
            return False
        return True


class IConfigWatcher(ABC):
    """Interface for watching configuration changes."""
    
    @abstractmethod
    def start_watching(self, config_path: Union[str, Path]) -> None:
        """
        Start watching configuration file for changes.
        
        Args:
            config_path: Path to configuration file to watch
        """
        pass
    
    @abstractmethod
    def stop_watching(self) -> None:
        """Stop watching configuration file."""
        pass
    
    @abstractmethod
    def is_watching(self) -> bool:
        """
        Check if currently watching for configuration changes.
        
        Returns:
            True if watching is active
        """
        pass
    
    @abstractmethod
    def set_change_callback(
        self, 
        callback: callable,
        debounce_seconds: float = 1.0
    ) -> None:
        """
        Set callback function to be called when configuration changes.
        
        Args:
            callback: Function to call on configuration change
            debounce_seconds: Minimum time between callback invocations
        """
        pass