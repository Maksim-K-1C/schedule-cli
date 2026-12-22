"""Тесты для конвейера run_pipeline и настройки логирования"""

import json
from pathlib import Path

import pytest

from schedulecli.analyzers import Schedule
from schedulecli.logger import setup_logging
from schedulecli.pipeline import run_pipeline


def test_run_pipeline_full_cycle(tmp_path: Path) -> None:
    """Проверяет полный цикл: загрузка, фильтрация и сохранение отчёта"""
    input_file = tmp_path / "input.json"
    output_file = tmp_path / "out" / "report.json"
    data = [
        {"title": "Пара 1", "date": "2026-12-08", "time": "09:00", "duration": 90, "category": "учёба"},
        {"title": "Бег", "date": "2026-12-08", "time": "19:00", "duration": 30, "category": "спорт"},
    ]
    input_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    summary = run_pipeline(
        input_path=input_file,
        output_path=output_file,
        date="2026-12-08",
        category="учёба",
        min_dur=60,
    )

    assert summary["total_events"] == 1
    assert summary["total_minutes"] == 90
    assert output_file.exists()


def test_setup_logging_creates_file(tmp_path: Path) -> None:
    """Проверяет создание файла журнала при настройке логгера"""
    log_path = tmp_path / "logs" / "test.log"
    logger = setup_logging(log_file=log_path, verbose=True)
    logger.info("Тестовое сообщение")
    assert log_path.exists()
    assert "Тестовое сообщение" in log_path.read_text(encoding="utf-8")


def test_run_pipeline_without_filters(tmp_path: Path) -> None:
    """Проверяет запуск конвейера без фильтров и сохранения файла"""
    input_file = tmp_path / "input.json"
    data = [
        {"title": "Событие 1", "date": "2026-12-08", "time": "10:00", "duration": 60, "category": "учёба"},
    ]
    input_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    summary = run_pipeline(input_path=input_file)
    assert summary["total_events"] == 1
    assert summary["conflicts"] == []


def test_run_pipeline_invalid_root_type(tmp_path: Path) -> None:
    """Проверяет ошибку, если в корне JSON не список, а словарь"""
    bad_file = tmp_path / "dict.json"
    bad_file.write_text('{"title": "Ошибка"}', encoding="utf-8")

    with pytest.raises(ValueError):
        Schedule.from_json(bad_file)
