"""Фабрики фильтров-замыканий для событий расписания"""

from typing import Any, Callable

Event = dict[str, Any]
EventFilter = Callable[[Event], bool]


def by_date(date: str) -> EventFilter:
    """Создаёт фильтр событий по точной дате"""

    def predicate(event: Event) -> bool:
        return event.get("date") == date

    return predicate


def by_category(category: str) -> EventFilter:
    """Создаёт фильтр событий по категории"""
    target = category.strip().lower()

    def predicate(event: Event) -> bool:
        event_cat = str(event.get("category", "")).strip().lower()
        return event_cat == target

    return predicate


def min_duration(minutes: int) -> EventFilter:
    """Создаёт фильтр событий по минимальной длительности в минутах"""

    def predicate(event: Event) -> bool:
        duration = int(event.get("duration", 0))
        return duration >= minutes

    return predicate


def compose_filters(*filters: EventFilter) -> EventFilter:
    """Объединяет несколько фильтров в один"""

    def combined_predicate(event: Event) -> bool:
        return all(f(event) for f in filters)

    return combined_predicate
