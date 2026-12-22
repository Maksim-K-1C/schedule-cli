"""Конвейер загрузки, фильтрации и анализа"""

import json
import logging
from pathlib import Path
from typing import Any

from schedulecli.analyzers import Schedule
from schedulecli.decorators import log_calls
from schedulecli.factories import EventFilter, by_category, by_date, min_duration

logger = logging.getLogger("schedulecli")


@log_calls
def run_pipeline(
    input_path: Path,
    output_path: Path | None = None,
    date: str | None = None,
    category: str | None = None,
    min_dur: int | None = None,
) -> dict[str, Any]:
    """Запускает полный цикл обработки расписания и возвращает итоговый отчёт"""
    schedule = Schedule.from_json(input_path)

    filters: list[EventFilter] = []
    if date:
        filters.append(by_date(date))
    if category:
        filters.append(by_category(category))
    if min_dur is not None:
        filters.append(min_duration(min_dur))

    if filters:
        logger.info(f"Применяем фильтры (количество: {len(filters)})")
        schedule = schedule.filter_by(*filters)

    summary = schedule.get_summary()

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        logger.info(f"Отчёт сохранён в файл: {output_path}")

    return summary
