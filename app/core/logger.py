import logging
import json
import sys
from app.core.config import get_settings

class JSONFormatter(logging.Formatter):
    """
    Formatter to output logs in JSON format.
    Includes NODE_ID in every log entry for distributed tracing.
    """
    def __init__(self):
        super().__init__()
        self.settings = get_settings()
        self.node_id = self.settings.NODE_ID
        self.role = self.settings.ROLE

    def format(self, record):
        log_entry = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "funcName": record.funcName,
            "line": record.lineno,
            "node_id": self.node_id,
            "role": self.role,
        }
        
        # Include exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
            
        return json.dumps(log_entry)

def setup_logger(name: str | None = None) -> logging.Logger:
    """
    Configures and returns a logger with JSON formatting.
    """
    logger = logging.getLogger(name if name else "app")
    logger.setLevel(logging.INFO)
    
    # Check if handler already exists to avoid duplicate logs
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        
    return logger

# Create a default logger instance for easy import
logger = setup_logger("distributed_app")
