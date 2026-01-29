"""
Configuration management for the Grocery Price Tracker.
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field

from .exceptions import ConfigurationError

@dataclass
class DatabaseConfig:
    """Database configuration."""
    type: str = "postgresql"
    host: str = "localhost"
    port: int = 5432
    database: str = "grocery_price_tracker"
    user: str = "postgres"
    password: str = "postgres"
    backup_enabled: bool = True
    backup_interval: int = 3600  # 1 hour
    connection_timeout: int = 30
    
    # SQLite fallback
    sqlite_path: str = "data/prices.db"
    sqlite_backup_enabled: bool = True
    sqlite_backup_interval: int = 3600
    sqlite_connection_timeout: int = 30

@dataclass
class SearchConfig:
    """Search configuration."""
    max_workers: int = 12
    timeout: int = 30
    retry_attempts: int = 3
    retry_delay: float = 1.0
    cache_ttl: int = 300
    enable_logging: bool = True
    max_results_per_store: int = 10

@dataclass
class CacheConfig:
    """Cache configuration."""
    type: str = "memory"  # memory, file, redis
    ttl: int = 300
    max_size: int = 1000
    file_path: str = "data/cache"

@dataclass
class LoggingConfig:
    """Logging configuration."""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_path: Optional[str] = "data/logs/app.log"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5

@dataclass
class GUIConfig:
    """GUI configuration."""
    window_title: str = "Grocery Price Tracker"
    window_size: tuple = (1200, 800)
    theme: str = "light"
    auto_refresh: bool = True
    refresh_interval: int = 300  # 5 minutes

@dataclass
class APIConfig:
    """API configuration."""
    enabled: bool = False
    host: str = "localhost"
    port: int = 8000
    cors_enabled: bool = True
    rate_limit: int = 100  # requests per minute

@dataclass
class AppConfig:
    """Main application configuration."""
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    search: SearchConfig = field(default_factory=SearchConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    gui: GUIConfig = field(default_factory=GUIConfig)
    api: APIConfig = field(default_factory=APIConfig)
    
    # Store configurations
    stores: Dict[str, Any] = field(default_factory=dict)
    
    # Basic necessities configuration
    necessities: Dict[str, Any] = field(default_factory=dict)

class ConfigManager:
    """Configuration manager."""
    
    def __init__(self, config_path: str = "config/settings.yaml"):
        self.config_path = Path(config_path)
        self.config = AppConfig()
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from file."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    if self.config_path.suffix.lower() == '.yaml':
                        config_data = yaml.safe_load(f)
                    else:
                        config_data = json.load(f)
                
                self._update_config(config_data)
                
            except Exception as e:
                raise ConfigurationError(f"Failed to load config: {str(e)}", config_key=str(self.config_path))
        else:
            # Create default config
            self._create_default_config()
    
    def _update_config(self, config_data: Dict[str, Any]) -> None:
        """Update configuration with loaded data."""
        # Update database config
        if 'database' in config_data:
            db_data = config_data['database']
            
            # Handle database type and connection details
            db_type = db_data.get('type', 'postgresql')
            
            if db_type == 'postgresql':
                self.config.database = DatabaseConfig(
                    type='postgresql',
                    host=db_data.get('host', 'localhost'),
                    port=db_data.get('port', 5432),
                    database=db_data.get('database', 'grocery_price_tracker'),
                    user=db_data.get('user', 'postgres'),
                    password=db_data.get('password', 'postgres'),
                    backup_enabled=db_data.get('backup_enabled', True),
                    backup_interval=db_data.get('backup_interval', 3600),
                    connection_timeout=db_data.get('connection_timeout', 30),
                    sqlite_path=db_data.get('sqlite', {}).get('path', 'data/prices.db'),
                    sqlite_backup_enabled=db_data.get('sqlite', {}).get('backup_enabled', True),
                    sqlite_backup_interval=db_data.get('sqlite', {}).get('backup_interval', 3600),
                    sqlite_connection_timeout=db_data.get('sqlite', {}).get('connection_timeout', 30)
                )
            else:
                # SQLite configuration
                self.config.database = DatabaseConfig(
                    type='sqlite',
                    host='localhost',
                    port=5432,
                    database='grocery_price_tracker',
                    user='postgres',
                    password='postgres',
                    backup_enabled=db_data.get('backup_enabled', True),
                    backup_interval=db_data.get('backup_interval', 3600),
                    connection_timeout=db_data.get('connection_timeout', 30),
                    sqlite_path=db_data.get('path', 'data/prices.db'),
                    sqlite_backup_enabled=db_data.get('backup_enabled', True),
                    sqlite_backup_interval=db_data.get('backup_interval', 3600),
                    sqlite_connection_timeout=db_data.get('connection_timeout', 30)
                )
        
        # Update search config
        if 'search' in config_data:
            search_data = config_data['search']
            self.config.search = SearchConfig(**search_data)
        
        # Update cache config
        if 'cache' in config_data:
            cache_data = config_data['cache']
            self.config.cache = CacheConfig(**cache_data)
        
        # Update logging config
        if 'logging' in config_data:
            logging_data = config_data['logging']
            self.config.logging = LoggingConfig(**logging_data)
        
        # Update GUI config
        if 'gui' in config_data:
            gui_data = config_data['gui']
            self.config.gui = GUIConfig(**gui_data)
        
        # Update API config
        if 'api' in config_data:
            api_data = config_data['api']
            self.config.api = APIConfig(**api_data)
        
        # Update stores
        if 'stores' in config_data:
            self.config.stores = config_data['stores']
        
        # Update necessities
        if 'necessities' in config_data:
            self.config.necessities = config_data['necessities']
    
    def _create_default_config(self) -> None:
        """Create default configuration file."""
        try:
            # Ensure config directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Default configuration
            default_config = {
                'database': {
                    'path': 'data/prices.db',
                    'backup_enabled': True,
                    'backup_interval': 3600,
                    'connection_timeout': 30
                },
                'search': {
                    'max_workers': 12,
                    'timeout': 30,
                    'retry_attempts': 3,
                    'retry_delay': 1.0,
                    'cache_ttl': 300,
                    'enable_logging': True,
                    'max_results_per_store': 10
                },
                'cache': {
                    'type': 'memory',
                    'ttl': 300,
                    'max_size': 1000,
                    'file_path': 'data/cache'
                },
                'logging': {
                    'level': 'INFO',
                    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    'file_path': 'data/logs/app.log',
                    'max_file_size': 10485760,
                    'backup_count': 5
                },
                'gui': {
                    'window_title': 'Grocery Price Tracker',
                    'window_size': [1200, 800],
                    'theme': 'light',
                    'auto_refresh': True,
                    'refresh_interval': 300
                },
                'api': {
                    'enabled': False,
                    'host': 'localhost',
                    'port': 8000,
                    'cors_enabled': True,
                    'rate_limit': 100
                }
            }
            
            # Save default config
            with open(self.config_path, 'w') as f:
                if self.config_path.suffix.lower() == '.yaml':
                    yaml.dump(default_config, f, default_flow_style=False, indent=2)
                else:
                    json.dump(default_config, f, indent=2)
            
        except Exception as e:
            raise ConfigurationError(f"Failed to create default config: {str(e)}")
    
    def get_config(self) -> AppConfig:
        """Get the application configuration."""
        return self.config
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a specific configuration value."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if hasattr(value, k):
                value = getattr(value, k)
            elif isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """Set a specific configuration value."""
        keys = key.split('.')
        config_obj = self.config
        
        # Navigate to the parent object
        for k in keys[:-1]:
            if hasattr(config_obj, k):
                config_obj = getattr(config_obj, k)
            elif isinstance(config_obj, dict):
                if k not in config_obj:
                    config_obj[k] = {}
                config_obj = config_obj[k]
            else:
                raise ConfigurationError(f"Invalid config key: {key}")
        
        # Set the value
        final_key = keys[-1]
        if hasattr(config_obj, final_key):
            setattr(config_obj, final_key, value)
        elif isinstance(config_obj, dict):
            config_obj[final_key] = value
        else:
            raise ConfigurationError(f"Invalid config key: {key}")
    
    def reload(self) -> bool:
        """Reload configuration from file."""
        try:
            self._load_config()
            return True
        except Exception as e:
            raise ConfigurationError(f"Failed to reload config: {str(e)}")
    
    def save(self) -> bool:
        """Save current configuration to file."""
        try:
            config_dict = {
                'database': {
                    'path': self.config.database.path,
                    'backup_enabled': self.config.database.backup_enabled,
                    'backup_interval': self.config.database.backup_interval,
                    'connection_timeout': self.config.database.connection_timeout
                },
                'search': {
                    'max_workers': self.config.search.max_workers,
                    'timeout': self.config.search.timeout,
                    'retry_attempts': self.config.search.retry_attempts,
                    'retry_delay': self.config.search.retry_delay,
                    'cache_ttl': self.config.search.cache_ttl,
                    'enable_logging': self.config.search.enable_logging,
                    'max_results_per_store': self.config.search.max_results_per_store
                },
                'cache': {
                    'type': self.config.cache.type,
                    'ttl': self.config.cache.ttl,
                    'max_size': self.config.cache.max_size,
                    'file_path': self.config.cache.file_path
                },
                'logging': {
                    'level': self.config.logging.level,
                    'format': self.config.logging.format,
                    'file_path': self.config.logging.file_path,
                    'max_file_size': self.config.logging.max_file_size,
                    'backup_count': self.config.logging.backup_count
                },
                'gui': {
                    'window_title': self.config.gui.window_title,
                    'window_size': list(self.config.gui.window_size),
                    'theme': self.config.gui.theme,
                    'auto_refresh': self.config.gui.auto_refresh,
                    'refresh_interval': self.config.gui.refresh_interval
                },
                'api': {
                    'enabled': self.config.api.enabled,
                    'host': self.config.api.host,
                    'port': self.config.api.port,
                    'cors_enabled': self.config.api.cors_enabled,
                    'rate_limit': self.config.api.rate_limit
                },
                'stores': self.config.stores,
                'necessities': self.config.necessities
            }
            
            with open(self.config_path, 'w') as f:
                if self.config_path.suffix.lower() == '.yaml':
                    yaml.dump(config_dict, f, default_flow_style=False, indent=2)
                else:
                    json.dump(config_dict, f, indent=2)
            
            return True
            
        except Exception as e:
            raise ConfigurationError(f"Failed to save config: {str(e)}")
    
    def validate(self) -> bool:
        """Validate configuration."""
        try:
            # Validate database config
            if self.config.database.type == 'sqlite':
                if not self.config.database.sqlite_path:
                    raise ConfigurationError("Database path cannot be empty", config_key="database.sqlite_path")
            elif self.config.database.type == 'postgresql':
                if not self.config.database.host:
                    raise ConfigurationError("Database host cannot be empty", config_key="database.host")
                if not self.config.database.database:
                    raise ConfigurationError("Database name cannot be empty", config_key="database.database")
                if not self.config.database.user:
                    raise ConfigurationError("Database user cannot be empty", config_key="database.user")
            
            # Validate search config
            if self.config.search.max_workers <= 0:
                raise ConfigurationError("Max workers must be positive", config_key="search.max_workers")
            
            if self.config.search.timeout <= 0:
                raise ConfigurationError("Timeout must be positive", config_key="search.timeout")
            
            # Validate GUI config
            if len(self.config.gui.window_size) != 2:
                raise ConfigurationError("Window size must be (width, height)", config_key="gui.window_size")
            
            if any(size <= 0 for size in self.config.gui.window_size):
                raise ConfigurationError("Window dimensions must be positive", config_key="gui.window_size")
            
            return True
            
        except ConfigurationError:
            raise
        except Exception as e:
            raise ConfigurationError(f"Configuration validation failed: {str(e)}")
    
    def load_stores_config(self, stores_path: str = "config/stores.json") -> Dict[str, Any]:
        """Load stores configuration."""
        stores_file = Path(stores_path)
        if stores_file.exists():
            try:
                with open(stores_file, 'r') as f:
                    stores_config = json.load(f)
                self.config.stores = stores_config
                return stores_config
            except Exception as e:
                raise ConfigurationError(f"Failed to load stores config: {str(e)}", config_key="stores")
        return {}
    
    def load_necessities_config(self, necessities_path: str = "config/necessities.json") -> Dict[str, Any]:
        """Load basic necessities configuration."""
        necessities_file = Path(necessities_path)
        if necessities_file.exists():
            try:
                with open(necessities_file, 'r') as f:
                    necessities_config = json.load(f)
                self.config.necessities = necessities_config
                return necessities_config
            except Exception as e:
                raise ConfigurationError(f"Failed to load necessities config: {str(e)}", config_key="necessities")
        return {}
