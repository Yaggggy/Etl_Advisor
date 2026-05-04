import logging
import sys
from datetime import datetime
from pathlib import Path
from pythonjsonlogger import jsonlogger
from app.core.config import settings

# Create logs directory
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

class CustomJsonFormatter(jsonlogger.JsonFormatter):
    def add_fields(self, log_record, record, message_dict):
        super(CustomJsonFormatter, self).add_fields(log_record, record, message_dict)
        log_record['timestamp'] = datetime.utcnow().isoformat()
        log_record['level'] = record.levelname
        log_record['logger_name'] = record.name

def setup_logger(name: str) -> logging.Logger:
    """Setup logger with JSON and console handlers"""
    logger = logging.getLogger(name)
    logger.setLevel(settings.log_level)

    # Remove existing handlers
    logger.handlers.clear()

    # JSON file handler
    json_handler = logging.FileHandler(log_dir / f"{name}.json")
    json_formatter = CustomJsonFormatter()
    json_handler.setFormatter(json_formatter)
    logger.addHandler(json_handler)

    # Console handler with simple formatting
    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger

# Create application logger
logger = setup_logger("etl_advisor")
