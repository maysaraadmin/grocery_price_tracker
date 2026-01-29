"""
Logging infrastructure for the application.
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

try:
    from core.config import ConfigManager
    from core.interfaces import LoggerInterface
except ImportError:
    # Fallback for direct execution
    ConfigManager = None
    LoggerInterface = object

class Logger(LoggerInterface):
    """Application logger with structured logging."""
    
    def __init__(self, name: str, config: Optional[dict] = None):
        self.name = name
        self.config = config or {}
        self.logger = logging.getLogger(name)
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup logger with handlers and formatters."""
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Set log level
        level = getattr(logging, self.config.get('level', 'INFO').upper())
        self.logger.setLevel(level)
        
        # Create formatter
        formatter = logging.Formatter(
            self.config.get('format', 
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # File handler
        file_path = self.config.get('file_path')
        if file_path:
            log_file = Path(file_path)
            log_file.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.handlers.RotatingFileHandler(
                filename=log_file,
                maxBytes=self.config.get('max_file_size', 10*1024*1024),  # 10MB
                backupCount=self.config.get('backup_count', 5),
                encoding='utf-8'
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
        
        # Prevent propagation to root logger
        self.logger.propagate = False
    
    def debug(self, message: str, **kwargs) -> None:
        """Log debug message."""
        self.logger.debug(message, extra=kwargs)
    
    def info(self, message: str, **kwargs) -> None:
        """Log info message."""
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs) -> None:
        """Log warning message."""
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, **kwargs) -> None:
        """Log error message."""
        self.logger.error(message, extra=kwargs)
    
    def critical(self, message: str, **kwargs) -> None:
        """Log critical message."""
        self.logger.critical(message, extra=kwargs)
    
    def exception(self, message: str, **kwargs) -> None:
        """Log exception with traceback."""
        self.logger.exception(message, extra=kwargs)
    
    def log_structured(self, level: str, message: str, **kwargs) -> None:
        """Log structured message with additional context."""
        extra_data = {
            'timestamp': datetime.now().isoformat(),
            'logger': self.name,
            **kwargs
        }
        
        log_method = getattr(self.logger, level.lower(), self.info)
        log_method(message, extra=extra_data)

# Global logger cache
_loggers: dict = {}

def get_logger(name: str, config: Optional[dict] = None) -> Logger:
    """Get or create a logger instance."""
    if name not in _loggers:
        _loggers[name] = Logger(name, config)
    return _loggers[name]

def setup_logging(config: Optional[dict] = None) -> None:
    """Setup global logging configuration."""
    if config is None:
        config_manager = ConfigManager()
        config = config_manager.get('logging')
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Configure all existing loggers
    for logger_name in logging.Logger.manager.loggerDict.keys():
        if logger_name.startswith('grocery_price_tracker'):
            logger = logging.getLogger(logger_name)
            logger.handlers.clear()
            
            level = getattr(logging, config.get('level', 'INFO').upper())
            logger.setLevel(level)
            
            formatter = logging.Formatter(config.get('format', 
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
            
            # Console handler
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(level)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)
            
            # File handler
            file_path = config.get('file_path')
            if file_path:
                log_file = Path(file_path)
                log_file.parent.mkdir(parents=True, exist_ok=True)
                
                file_handler = logging.handlers.RotatingFileHandler(
                    filename=log_file,
                    maxBytes=config.get('max_file_size', 10*1024*1024),
                    backupCount=config.get('backup_count', 5),
                    encoding='utf-8'
                )
                file_handler.setLevel(level)
                file_handler.setFormatter(formatter)
                logger.addHandler(file_handler)
            
            logger.propagate = False

class StructuredLogger:
    """Helper class for structured logging."""
    
    def __init__(self, name: str):
        self.logger = get_logger(name)
    
    def log_request(self, method: str, url: str, status: int, 
                   duration: float, **kwargs):
        """Log HTTP request."""
        self.log_structured('info', f"{method} {url}", 
                           method=method, url=url, status=status, 
                           duration=duration, **kwargs)
    
    def log_search(self, query: str, results_count: int, 
                   duration: float, **kwargs):
        """Log search operation."""
        self.log_structured('info', f"Search: {query}", 
                           query=query, results_count=results_count,
                           duration=duration, **kwargs)
    
    def log_error(self, operation: str, error: Exception, **kwargs):
        """Log error with context."""
        self.log_structured('error', f"Error in {operation}: {str(error)}", 
                           operation=operation, error_type=type(error).__name__,
                           error_message=str(error), **kwargs)
    
    def log_structured(self, level: str, message: str, **kwargs):
        """Log structured message."""
        extra_data = {
            'timestamp': datetime.now().isoformat(),
            'logger': self.logger.name,
            **kwargs
        }
        
        log_method = getattr(self.logger, level.lower(), self.logger.info)
        log_method(message, extra=extra_data)
