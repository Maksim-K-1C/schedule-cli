"""Тесты для фабрик фильтров-замыканий"""

from schedulecli.factories import by_category, by_date, compose_filters, min_duration

SAMPLE_EVENTS = [
    {"title": "A", "date": "2026-12-08", "time": "10:00", "duration": 90, "category": "учёба"},
    {"title": "B", "date": "2026-12-08", "time": "12:00", "duration": 45, "category": "Спорт"},
    {"title": "C", "date": "2026-12-09", "time": "14:00", "duration": 60, "category": "работа"},
]

def test_by_date_filter() -> None:
    """Проверяет фильтрацию по точной дате"""
    flt = by_date("2026-12-08")
    res = [e for e in SAMPLE_EVENTS if flt(e)]
    assert len(res) == 2

def test_by_category_case_insensitive() -> None:
    """Проверяет фильтрацию по категории без учёта регистра"""
    flt = by_category("  спорт ")
    res = [e for e in SAMPLE_EVENTS if flt(e)]
    assert len(res) == 1
    assert res[0]["title"] == "B"

def test_min_duration_filter() -> None:
    """Проверяет фильтрацию по минимальной длительности"""
    flt = min_duration(60)
    res = [e for e in SAMPLE_EVENTS if flt(e)]
    assert [e["title"] for e in res] == ["A", "C"]

def test_compose_filters() -> None:
    """Проверяет объединение нескольких фильтров через compose_filters"""
    flt = compose_filters(by_date("2026-12-08"), min_duration(60))
    res = [e for e in SAMPLE_EVENTS if flt(e)]
    assert len(res) == 1
    assert res[0]["title"] == "A"
