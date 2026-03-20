import logging
import sys
from pathlib import Path
from datetime import datetime


LOG_DIR = Path("logs")


def setup_logging(log_level: str = "INFO") -> logging.Logger:
    LOG_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d")
    log_file = LOG_DIR / f"trading_bot_{timestamp}.log"

    fmt = "%(asctime)s  %(levelname)-8s  %(name)s  |  %(message)s"
    date_fmt = "%Y-%m-%d %H:%M:%S"

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    # File handler — captures everything DEBUG+
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(fmt, datefmt=date_fmt))

    # Console handler — INFO+ only, no traceback noise
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    ch.setFormatter(logging.Formatter("%(levelname)-8s  %(message)s"))

    root.addHandler(fh)
    root.addHandler(ch)

    logger = logging.getLogger("trading_bot")
    logger.info("Logging initialised → %s", log_file)
    return logger
