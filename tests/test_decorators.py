"""Тесты для модуля декораторов"""

import logging
from schedulecli.decorators import count_calls, log_calls, measure_time

def test_count_calls_increments() -> None:
    """Проверяет подсчёт количества вызовов функции"""

    @count_calls
    def sample(x: int) -> int:
        return x * 2

    assert sample.calls == 0
    assert sample(3) == 6
    assert sample(4) == 8
    assert sample.calls == 2

def test_log_calls_preserves_metadata(caplog) -> None:
    """Проверяет сохранение имени функции и запись в DEBUG-лог"""

    @log_calls
    def my_func() -> str:
        """Документация функции"""
        return "ok"

    assert my_func.__name__ == "my_func"
    assert my_func.__doc__ == "Документация функции"

    with caplog.at_level(logging.DEBUG, logger="schedulecli"):
        assert my_func() == "ok"
    assert "Вызов функции 'my_func'" in caplog.text

def test_measure_time_returns_result(caplog) -> None:
    """Проверяет, что декоратор замера времени возвращает исходный результат"""

    @measure_time
    def add(a: int, b: int) -> int:
        return a + b

    with caplog.at_level(logging.DEBUG, logger="schedulecli"):
        assert add(2, 3) == 5
    assert "Время выполнения 'add'" in caplog.text
