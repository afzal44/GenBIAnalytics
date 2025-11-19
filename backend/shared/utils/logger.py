"""
Centralized logging utility
"""
import json
import logging
from datetime import datetime
from typing import Any, Dict

class StructuredLogger:
    """JSON structured logger for CloudWatch"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(message)s'))
            self.logger.addHandler(handler)
    
    def _log(self, level: str, message: str, **kwargs):
        """Log structured JSON message"""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': level,
            'message': message,
            **kwargs
        }
        
        if level == 'INFO':
            self.logger.info(json.dumps(log_entry))
        elif level == 'ERROR':
            self.logger.error(json.dumps(log_entry))
        elif level == 'WARNING':
            self.logger.warning(json.dumps(log_entry))
        elif level == 'DEBUG':
            self.logger.debug(json.dumps(log_entry))
    
    def info(self, message: str, **kwargs):
        self._log('INFO', message, **kwargs)
    
    def error(self, message: str, **kwargs):
        self._log('ERROR', message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        self._log('WARNING', message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        self._log('DEBUG', message, **kwargs)

def get_logger(name: str) -> StructuredLogger:
    """Get logger instance"""
    return StructuredLogger(name)
