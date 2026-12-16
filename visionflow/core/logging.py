"""Structured logging configuration compatible with VisionFlow's log analyzer."""

from __future__ import annotations

import logging

from visionflow.core.config import settings

LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def setup_logging() -> None:
    """Configure root logging with VisionFlow's pipe-delimited format."""
    level = getattr(logging, settings.log_level.upper(), logging.INFO)
    logging.basicConfig(level=level, format=LOG_FORMAT, force=True)
