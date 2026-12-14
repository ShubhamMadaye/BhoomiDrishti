import logging
import sys
from app.config import settings


def setup_logging() -> logging.Logger:
    """
    Configures structured logging for BhoomiDrishti backend service.
    """
    log_format = "%(asctime)s | %(levelname)-8s | [%(name)s] | %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    logging.basicConfig(
        level=level,
        format=log_format,
        datefmt=date_format,
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True
    )

    logger = logging.getLogger(settings.PROJECT_NAME)
    logger.setLevel(level)
    return logger


logger = setup_logging()
