import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from contextvars import ContextVar

# ContextVar to store the current request ID for request correlation in logs
request_id_context: ContextVar[str] = ContextVar("request_id", default="-")

class RequestIdFilter(logging.Filter):
    """
    Logging filter that injects the current request_id from contextvars
    into the log record.
    """
    def filter(self, record):
        record.request_id = request_id_context.get()
        return True

def setup_logging():
    """
    Configures application-wide logging.
    Logs are written to both standard output and a rotating file inside the 'logs' folder.
    """
    log_level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    # Resolve log level dynamically
    log_level = getattr(logging, log_level_name, logging.INFO)
    
    # Ensure the logs directory exists in the project root
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    logs_dir = os.path.join(project_root, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    
    # Format of the log messages
    log_format = "[%(asctime)s] [%(levelname)s] [%(name)s] [%(request_id)s] [%(filename)s:%(lineno)d] - %(message)s"
    formatter = logging.Formatter(log_format)
    
    # Create request ID filter
    req_filter = RequestIdFilter()
    
    # Console Handler (stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(req_filter)
    
    # File Handler (rotating log files to avoid filling up the disk)
    file_path = os.path.join(logs_dir, "app.log")
    file_handler = RotatingFileHandler(
        file_path, 
        maxBytes=5 * 1024 * 1024,  # 5MB per file
        backupCount=3,              # Keep up to 3 old files
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler.addFilter(req_filter)
    
    # Configure the root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Clear existing handlers to prevent duplicate logs (e.g. from uvicorn default setup)
    root_logger.handlers = []
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    # Quiet down noisy third-party loggers if log level is not DEBUG
    if log_level_name != "DEBUG":
        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    
    logger = logging.getLogger("app")
    logger.info("Logging initialized successfully. Level: %s", log_level_name)
