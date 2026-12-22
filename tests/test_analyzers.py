"""Тесты для класса Schedule и анализа расписания"""

from pathlib import Path
import pytest
from schedulecli.analyzers import Schedule
from schedulecli.factories import by_category

EVENTS = [
    {"title": "Лекция", "date": "2026-12-08", "time": "10:00", "duration": 90, "category": "учёба"},
    {"title": "Консультация", "date": "2026-12-08", "time": "11:00", "duration": 60, "category": "учёба"},
    {"title": "Спорт", "date": "2026-12-09", "time": "18:00", "duration": 45, "category": "спорт"},
]

def test_schedule_magic_methods() -> None:
    """Проверяет __len__, __iter__, __repr__ и __eq__"""
    s1 = Schedule.from_events_list(EVENTS)
    s2 = Schedule.from_events_list(EVENTS)
    assert len(s1) == 3
    assert list(s1)[0]["title"] == "Лекция"
    assert "3 шт." in repr(s1)
    assert s1 == s2

def test_find_conflicts_detects_overlap() -> None:
    """Проверяет обнаружение пересечений по времени в один день"""
    schedule = Schedule.from_events_list(EVENTS)
    conflicts = schedule.find_conflicts()
    assert len(conflicts) == 1
    assert conflicts[0]["first"] == "Лекция"
    assert conflicts[0]["second"] == "Консультация"

def test_daily_load_calculation() -> None:
    """Проверяет подсчёт суммарной занятости по дням"""
    schedule = Schedule.from_events_list(EVENTS)
    assert schedule.daily_load() == {"2026-12-08": 150, "2026-12-09": 45}

def test_filter_by_returns_new_schedule() -> None:
    """Проверяет, что filter_by не меняет исходный объект"""
    schedule = Schedule.from_events_list(EVENTS)
    filtered = schedule.filter_by(by_category("спорт"))
    assert len(schedule) == 3
    assert len(filtered) == 1

def test_from_json_edge_cases(tmp_path: Path) -> None:
    """Проверяет граничные случаи: пустой файл, невалидный JSON и отсутствие файла"""
    empty_file = tmp_path / "empty.json"
    empty_file.write_text("", encoding="utf-8")
    assert len(Schedule.from_json(empty_file)) == 0

    broken_file = tmp_path / "broken.json"
    broken_file.write_text("{bad json", encoding="utf-8")
    with pytest.raises(ValueError):
        Schedule.from_json(broken_file)

    with pytest.raises(FileNotFoundError):
        Schedule.from_json(tmp_path / "missing.json")
