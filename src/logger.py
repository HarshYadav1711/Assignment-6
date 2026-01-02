import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


class TradingLogger:
    def __init__(self, name: str, log_dir: Optional[Path] = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        if not self.logger.handlers:
            formatter = logging.Formatter(
                fmt='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
            
            if log_dir:
                log_dir.mkdir(parents=True, exist_ok=True)
                file_handler = logging.FileHandler(
                    log_dir / f"trading_{datetime.now().strftime('%Y%m%d')}.log"
                )
                file_handler.setLevel(logging.DEBUG)
                file_handler.setFormatter(formatter)
                self.logger.addHandler(file_handler)
    
    def debug(self, message: str, context: Optional[dict] = None):
        self._log(self.logger.debug, message, context)
    
    def info(self, message: str, context: Optional[dict] = None):
        self._log(self.logger.info, message, context)
    
    def warning(self, message: str, context: Optional[dict] = None):
        self._log(self.logger.warning, message, context)
    
    def error(self, message: str, context: Optional[dict] = None):
        self._log(self.logger.error, message, context)
    
    def critical(self, message: str, context: Optional[dict] = None):
        self._log(self.logger.critical, message, context)
    
    def _log(self, log_func, message: str, context: Optional[dict]):
        if context:
            context_str = " | ".join(f"{k}={v}" for k, v in context.items())
            log_func(f"{message} | {context_str}")
        else:
            log_func(message)

