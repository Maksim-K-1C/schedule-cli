"""Пакет schedulecli для анализа и фильтрации расписания"""

from .logger import setup_logging
from .pipeline import run_pipeline

__version__ = "0.1.0"
__all__ = ["setup_logging", "run_pipeline", "__version__"]
