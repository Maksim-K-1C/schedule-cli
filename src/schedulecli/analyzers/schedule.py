"""Анализатор расписания, класс Schedule, поиск накладок и подсчёт нагрузки"""

import json
import logging
from pathlib import Path
from typing import Any, Iterator

from schedulecli.decorators import count_calls, log_calls, measure_time
from schedulecli.factories import Event, EventFilter, compose_filters

logger = logging.getLogger("schedulecli")

REQUIRED_FIELDS = {"title", "date", "time", "duration", "category"}


def _time_to_minutes(time_str: str) -> int:
    """Переводит время в количество минут от начала дня."""
    hours_str, mins_str = time_str.split(":")
    return int(hours_str) * 60 + int(mins_str)


class Schedule:
    """Класс для хранения, фильтрации и анализа расписания событий"""

    def __init__(self, events: list[Event]) -> None:
        """Инициализирует расписание и проверяет структуру событий"""
        self.events: list[Event] = []
        for idx, item in enumerate(events):
            if not isinstance(item, dict) or not REQUIRED_FIELDS.issubset(item.keys()):
                raise ValueError(f"Событие #{idx} имеет неверный формат или неполные поля")
            self.events.append(dict(item))

    def __len__(self) -> int:
        """Возвращает количество событий в расписании"""
        return len(self.events)

    def __iter__(self) -> Iterator[Event]:
        """Позволяет итерироваться по событиям расписания в цикле for"""
        return iter(self.events)

    def __repr__(self) -> str:
        """Возвращает отладочное строковое представление объекта"""
        return f"Schedule(events={len(self.events)} шт.)"

    def __eq__(self, other: object) -> bool:
        """Сравнивает два расписания по списку их событий"""
        if not isinstance(other, Schedule):
            return NotImplemented
        return self.events == other.events

    @classmethod
    def from_events_list(cls, events: list[Event]) -> "Schedule":
        """Создаёт объект Schedule из списка словарей"""
        logger.debug(f"Создание Schedule из списка ({len(events)} элементов)")
        return cls(events)

    @classmethod
    @log_calls
    def from_json(cls, file_path: Path) -> "Schedule":
        """Загружает расписание из JSON-файла"""
        if not file_path.exists():
            logger.error(f"Файл не найден: {file_path}")
            raise FileNotFoundError(f"Файл расписания не найден: {file_path}")

        content = file_path.read_text(encoding="utf-8").strip()
        if not content:
            logger.warning(f"Файл {file_path} пуст, создано пустое расписание")
            return cls([])

        try:
            data = json.loads(content)
        except json.JSONDecodeError as exc:
            logger.error(f"Ошибка разбора JSON в файле {file_path}: {exc}")
            raise ValueError(f"Некорректный JSON в файле {file_path}") from exc

        if not isinstance(data, list):
            logger.error("Ожидался список событий в корне JSON-файла")
            raise ValueError("JSON-файл должен содержать список событий")

        if len(data) == 0:
            logger.warning(f"В файле {file_path} нет ни одного события")

        logger.info(f"Загружено событий из файла: {len(data)}")
        return cls(data)

    @count_calls
    def filter_by(self, *filters: EventFilter) -> "Schedule":
        """Возвращает новое расписание, отфильтрованное по переданным правилам"""
        combined = compose_filters(*filters)
        filtered = [event for event in self.events if combined(event)]
        logger.debug(f"После фильтрации осталось событий: {len(filtered)}")
        return Schedule(filtered)

    @measure_time
    def find_conflicts(self) -> list[dict[str, Any]]:
        """Находит пары событий в одну дату, которые пересекаются по времени"""
        conflicts: list[dict[str, Any]] = []
        # Группируем события по дате
        by_day: dict[str, list[Event]] = {}
        for event in self.events:
            by_day.setdefault(event["date"], []).append(event)

        for date, day_events in sorted(by_day.items()):
            # Сортируем события дня по времени начала
            sorted_events = sorted(day_events, key=lambda e: _time_to_minutes(e["time"]))
            for i in range(len(sorted_events)):
                start_a = _time_to_minutes(sorted_events[i]["time"])
                end_a = start_a + int(sorted_events[i]["duration"])

                for j in range(i + 1, len(sorted_events)):
                    start_b = _time_to_minutes(sorted_events[j]["time"])
                    # Если второе событие началось раньше, чем закончилось первое — это накладка
                    if start_b < end_a:
                        conflicts.append(
                            {
                                "date": date,
                                "first": sorted_events[i]["title"],
                                "second": sorted_events[j]["title"],
                            }
                        )
                    else:
                        break

        if conflicts:
            logger.warning(f"Обнаружено пересечений по времени: {len(conflicts)}")
        else:
            logger.debug("Пересечений по времени не найдено")

        return conflicts

    def daily_load(self) -> dict[str, int]:
        """Подсчитывает суммарную длительность событий по каждой дате"""
        load: dict[str, int] = {}
        for event in self.events:
            date = event["date"]
            load[date] = load.get(date, 0) + int(event["duration"])
        return dict(sorted(load.items()))

    def get_summary(self) -> dict[str, Any]:
        """Формирует итоговый отчёт по расписанию"""
        total_minutes = sum(int(e["duration"]) for e in self.events)
        return {
            "total_events": len(self.events),
            "total_minutes": total_minutes,
            "daily_load_minutes": self.daily_load(),
            "conflicts": self.find_conflicts(),
            "events": self.events,
        }
