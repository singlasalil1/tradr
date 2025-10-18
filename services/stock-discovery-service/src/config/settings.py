"""
Configuration settings for the stock discovery service.
"""

import os
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path
import yaml
from datetime import timedelta

logger = logging.getLogger(__name__)


@dataclass
class DatabaseConfig:
    """Database configuration."""
    url: Optional[str] = None
    host: str = "localhost"
    port: int = 5432
    database: str = "stock_discovery"
    username: str = "postgres"
    password: str = ""
    pool_size: int = 10
    max_overflow: int = 20
    pool_timeout: int = 30
    pool_recycle: int = 3600


@dataclass
class RedisConfig:
    """Redis configuration for caching."""
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: Optional[str] = None
    decode_responses: bool = True
    socket_timeout: int = 5
    socket_connect_timeout: int = 5
    retry_on_timeout: bool = True
    max_connections: int = 50


@dataclass
class ProviderConfig:
    """Data provider configuration."""
    name: str
    enabled: bool = True
    is_default: bool = False
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    rate_limit: float = 0.2  # Seconds between requests
    timeout: int = 30
    max_retries: int = 3
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CacheConfig:
    """Cache configuration."""
    enabled: bool = True
    default_ttl: int = 300  # 5 minutes
    market_data_ttl: int = 60  # 1 minute for market data
    instrument_ttl: int = 3600  # 1 hour for instrument details
    screener_ttl: int = 60  # 1 minute for screener results
    max_size: int = 10000  # Maximum cache entries
    cleanup_interval: int = 300  # Cleanup interval in seconds


@dataclass
class APIConfig:
    """API server configuration."""
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    reload: bool = False
    workers: int = 1
    max_request_size: int = 16 * 1024 * 1024  # 16MB
    cors_origins: List[str] = field(default_factory=lambda: ["*"])
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = field(default_factory=lambda: ["*"])
    cors_allow_headers: List[str] = field(default_factory=lambda: ["*"])


@dataclass
class MCPConfig:
    """MCP server configuration."""
    enabled: bool = True
    name: str = "stock-discovery"
    version: str = "1.0.0"
    description: str = "Stock Discovery MCP Server"
    max_results_per_tool: int = 100


@dataclass
class LoggingConfig:
    """Logging configuration."""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_path: Optional[str] = None
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5
    console_output: bool = True


@dataclass
class ServiceConfig:
    """Service-level configuration."""
    max_workers: int = 3
    request_timeout: int = 30
    batch_size: int = 50
    enable_metrics: bool = True
    metrics_port: int = 9090
    health_check_interval: int = 60


@dataclass
class Settings:
    """Main settings configuration."""
    environment: str = "development"
    debug: bool = False
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    redis: RedisConfig = field(default_factory=RedisConfig)
    providers: List[ProviderConfig] = field(default_factory=list)
    cache: CacheConfig = field(default_factory=CacheConfig)
    api: APIConfig = field(default_factory=APIConfig)
    mcp: MCPConfig = field(default_factory=MCPConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    service: ServiceConfig = field(default_factory=ServiceConfig)

    @classmethod
    def load_from_file(cls, config_path: str) -> 'Settings':
        """Load settings from a YAML configuration file."""
        config_path = Path(config_path)

        if not config_path.exists():
            logger.warning(f"Config file {config_path} not found, using defaults")
            return cls()

        try:
            with open(config_path, 'r') as f:
                config_data = yaml.safe_load(f) or {}

            return cls.from_dict(config_data)

        except Exception as e:
            logger.error(f"Error loading config from {config_path}: {e}")
            return cls()

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Settings':
        """Create settings from dictionary."""
        settings = cls()

        # Update basic settings
        settings.environment = data.get('environment', settings.environment)
        settings.debug = data.get('debug', settings.debug)

        # Update database config
        if 'database' in data:
            db_config = data['database']
            settings.database = DatabaseConfig(**{
                k: v for k, v in db_config.items()
                if hasattr(DatabaseConfig, k)
            })

        # Update Redis config
        if 'redis' in data:
            redis_config = data['redis']
            settings.redis = RedisConfig(**{
                k: v for k, v in redis_config.items()
                if hasattr(RedisConfig, k)
            })

        # Update provider configs
        if 'providers' in data:
            settings.providers = []
            for provider_data in data['providers']:
                settings.providers.append(ProviderConfig(**{
                    k: v for k, v in provider_data.items()
                    if hasattr(ProviderConfig, k)
                }))

        # Update cache config
        if 'cache' in data:
            cache_config = data['cache']
            settings.cache = CacheConfig(**{
                k: v for k, v in cache_config.items()
                if hasattr(CacheConfig, k)
            })

        # Update API config
        if 'api' in data:
            api_config = data['api']
            settings.api = APIConfig(**{
                k: v for k, v in api_config.items()
                if hasattr(APIConfig, k)
            })

        # Update MCP config
        if 'mcp' in data:
            mcp_config = data['mcp']
            settings.mcp = MCPConfig(**{
                k: v for k, v in mcp_config.items()
                if hasattr(MCPConfig, k)
            })

        # Update logging config
        if 'logging' in data:
            logging_config = data['logging']
            settings.logging = LoggingConfig(**{
                k: v for k, v in logging_config.items()
                if hasattr(LoggingConfig, k)
            })

        # Update service config
        if 'service' in data:
            service_config = data['service']
            settings.service = ServiceConfig(**{
                k: v for k, v in service_config.items()
                if hasattr(ServiceConfig, k)
            })

        return settings

    @classmethod
    def from_env(cls) -> 'Settings':
        """Create settings from environment variables."""
        settings = cls()

        # Basic settings
        settings.environment = os.getenv('ENVIRONMENT', settings.environment)
        settings.debug = os.getenv('DEBUG', str(settings.debug)).lower() == 'true'

        # Database settings
        if os.getenv('DATABASE_URL'):
            settings.database.url = os.getenv('DATABASE_URL')
        settings.database.host = os.getenv('DATABASE_HOST', settings.database.host)
        settings.database.port = int(os.getenv('DATABASE_PORT', str(settings.database.port)))
        settings.database.database = os.getenv('DATABASE_NAME', settings.database.database)
        settings.database.username = os.getenv('DATABASE_USER', settings.database.username)
        settings.database.password = os.getenv('DATABASE_PASSWORD', settings.database.password)

        # Redis settings
        settings.redis.host = os.getenv('REDIS_HOST', settings.redis.host)
        settings.redis.port = int(os.getenv('REDIS_PORT', str(settings.redis.port)))
        settings.redis.password = os.getenv('REDIS_PASSWORD')

        # API settings
        settings.api.host = os.getenv('API_HOST', settings.api.host)
        settings.api.port = int(os.getenv('API_PORT', str(settings.api.port)))
        settings.api.debug = os.getenv('API_DEBUG', str(settings.api.debug)).lower() == 'true'

        # Provider API keys
        av_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        if av_key:
            settings.providers.append(ProviderConfig(
                name='alphavantage',
                enabled=True,
                api_key=av_key
            ))

        # Always add Yahoo Finance provider
        yf_provider = ProviderConfig(
            name='yfinance',
            enabled=True,
            is_default=True
        )
        if yf_provider not in settings.providers:
            settings.providers.append(yf_provider)

        # Logging settings
        settings.logging.level = os.getenv('LOG_LEVEL', settings.logging.level)
        settings.logging.file_path = os.getenv('LOG_FILE')

        # Service settings
        settings.service.max_workers = int(os.getenv('MAX_WORKERS', str(settings.service.max_workers)))

        return settings

    def get_provider_config(self, provider_name: str) -> Optional[ProviderConfig]:
        """Get configuration for a specific provider."""
        for provider in self.providers:
            if provider.name.lower() == provider_name.lower():
                return provider
        return None

    def validate(self) -> List[str]:
        """Validate configuration and return list of issues."""
        issues = []

        # Validate providers
        if not self.providers:
            issues.append("No data providers configured")

        default_providers = [p for p in self.providers if p.is_default]
        if len(default_providers) > 1:
            issues.append("Multiple default providers configured")

        # Validate API settings
        if self.api.port <= 0 or self.api.port > 65535:
            issues.append(f"Invalid API port: {self.api.port}")

        # Validate cache settings
        if self.cache.default_ttl <= 0:
            issues.append("Cache TTL must be positive")

        # Validate service settings
        if self.service.max_workers <= 0:
            issues.append("Max workers must be positive")

        return issues

    def to_dict(self) -> Dict[str, Any]:
        """Convert settings to dictionary."""
        return {
            'environment': self.environment,
            'debug': self.debug,
            'database': {
                'url': self.database.url,
                'host': self.database.host,
                'port': self.database.port,
                'database': self.database.database,
                'username': self.database.username,
                'pool_size': self.database.pool_size,
                'max_overflow': self.database.max_overflow,
                'pool_timeout': self.database.pool_timeout,
                'pool_recycle': self.database.pool_recycle
            },
            'redis': {
                'host': self.redis.host,
                'port': self.redis.port,
                'db': self.redis.db,
                'socket_timeout': self.redis.socket_timeout,
                'max_connections': self.redis.max_connections
            },
            'providers': [
                {
                    'name': p.name,
                    'enabled': p.enabled,
                    'is_default': p.is_default,
                    'rate_limit': p.rate_limit,
                    'timeout': p.timeout,
                    'max_retries': p.max_retries,
                    'config': p.config
                }
                for p in self.providers
            ],
            'cache': {
                'enabled': self.cache.enabled,
                'default_ttl': self.cache.default_ttl,
                'market_data_ttl': self.cache.market_data_ttl,
                'instrument_ttl': self.cache.instrument_ttl,
                'screener_ttl': self.cache.screener_ttl,
                'max_size': self.cache.max_size,
                'cleanup_interval': self.cache.cleanup_interval
            },
            'api': {
                'host': self.api.host,
                'port': self.api.port,
                'debug': self.api.debug,
                'workers': self.api.workers,
                'cors_origins': self.api.cors_origins
            },
            'mcp': {
                'enabled': self.mcp.enabled,
                'name': self.mcp.name,
                'version': self.mcp.version,
                'description': self.mcp.description,
                'max_results_per_tool': self.mcp.max_results_per_tool
            },
            'logging': {
                'level': self.logging.level,
                'format': self.logging.format,
                'file_path': self.logging.file_path,
                'console_output': self.logging.console_output
            },
            'service': {
                'max_workers': self.service.max_workers,
                'request_timeout': self.service.request_timeout,
                'batch_size': self.service.batch_size,
                'enable_metrics': self.service.enable_metrics,
                'health_check_interval': self.service.health_check_interval
            }
        }


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get the global settings instance."""
    global _settings

    if _settings is None:
        # Try to load from config file first
        config_file = os.getenv('CONFIG_FILE', 'config.yaml')
        if Path(config_file).exists():
            _settings = Settings.load_from_file(config_file)
        else:
            # Fallback to environment variables
            _settings = Settings.from_env()

        # Validate settings
        issues = _settings.validate()
        if issues:
            logger.warning(f"Configuration issues found: {', '.join(issues)}")

    return _settings


def set_settings(settings: Settings) -> None:
    """Set the global settings instance (mainly for testing)."""
    global _settings
    _settings = settings


def reload_settings() -> Settings:
    """Reload settings from configuration sources."""
    global _settings
    _settings = None
    return get_settings()