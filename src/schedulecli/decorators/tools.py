"""Декораторы для логирования, подсчёта вызовов и замера времени."""

import functools
import logging
import time
from typing import Any, Callable

logger = logging.getLogger("schedulecli")


def log_calls(func: Callable) -> Callable:
    """Логирует вызов функции и её возвращаемое значение на уровне DEBUG"""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug(f"Вызов функции '{func.__name__}'")
        result = func(*args, **kwargs)
        logger.debug(f"Функция '{func.__name__}' успешно завершилась")
        return result

    return wrapper


def count_calls(func: Callable) -> Callable:
    """Подсчитывает количество вызовов функции"""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1
        return func(*args, **kwargs)

    wrapper.calls = 0
    return wrapper


def measure_time(func: Callable) -> Callable:
    """Новый декоратор, замеряет время выполнения функции в миллисекундах"""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.debug(f"Время выполнения '{func.__name__}': {elapsed_ms:.3f} мс")
        return result

    return wrapper
