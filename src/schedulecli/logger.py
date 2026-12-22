"""Настройка логирования"""

import logging
from pathlib import Path


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает вывод логов одновременно в консоль и в файл.
    log_file: Путь к файлу журнала
    verbose: Если True, в консоль выводятся сообщения уровня DEBUG
    Returns: настроенный объект логгера
    """
    logger = logging.getLogger("schedulecli")
    logger.setLevel(logging.DEBUG)

    #очищаем старые обработчики, чтобы при повторном не дублировалось
    if logger.handlers:
        logger.handlers.clear()

    #формат лога: [2026-12-22 18:30:00] [INFO] Сообщение
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    #вывод в консоль (зависит от --verbose)
    console_level = logging.DEBUG if verbose else logging.INFO
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)

    #вывод в файл
    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
