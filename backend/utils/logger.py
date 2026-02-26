"""
Logger Utility
==============
Provides a pre-configured, structured logger for the entire backend.
Every module should import `get_logger` and create a module-level
logger instance::

    from utils.logger import get_logger
    logger = get_logger(__name__)
"""

import logging
import sys


def get_logger(name: str, level: int = logging.DEBUG) -> logging.Logger:
    """
    Create and return a logger with a consistent format.

    Parameters
    ----------
    name : str
        Typically ``__name__`` of the calling module.
    level : int, optional
        Logging level (default: DEBUG).

    Returns
    -------
    logging.Logger
        Configured logger instance.
    """
    logger = logging.getLogger(name)

    # TODO: Set up a StreamHandler with a formatted output.
    #       Format:  "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    #       Datefmt: "%Y-%m-%d %H:%M:%S"
    #       Only add the handler if logger.handlers is empty (prevent duplicates).
    #       Set the logger level at the end.
    # ─── YOUR CODE HERE ──────────────────────────────────────
    '''if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.setLevel(level)'''
    # ─────────────────────────────────────────────────────────

    return logger
