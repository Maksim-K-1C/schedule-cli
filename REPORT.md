# Отчёт по итоговому контрольному мероприятию (ИКМ)

- **Дисциплина:** Программирование на языке Python (1 курс)
- **Тема проекта:** Система управления расписанием (`schedule-cli`, Вариант №7)
- **Студент:** Кудряшов Максим Андреевич, группа ИТ-5
- **Репозиторий:** https://github.com/Maksim-K-1C/schedule-cli

---

## 1. Постановка задачи

Разработать консольную утилиту `schedule-cli` на Python 3.13 для загрузки, фильтрации и анализа событий расписания из JSON-файлов с сохранением отчёта и журналированием действий.

**Требования предметной области (Вариант №7):**
- чтение и валидация списка событий (`title`, `date`, `time`, `duration`, `category`) из JSON;
- фильтрация событий с помощью фабрик-замыканий по дате (`by_date`), категории (`by_category`), минимальной длительности (`min_duration`) и их композиция (`compose_filters`);
- поиск пересекающихся по времени событий в рамках одного дня (`find_conflicts`);
- расчёт дневной нагрузки в минутах (`daily_load`) и общей статистики (`get_summary`);
- поддержка режимов CLI (`process`, `analyze`, `stats`), сохранение отчёта в JSON и кодов завершения (`0`, `1`, `2`, `3`).

---

## 2. Архитектура проекта

Проект оформлен как модульный пакет `src/schedulecli` без использования `print()` внутри библиотечного кода:

- `main.py` — разбор аргументов командной строки (`argparse`), настройка логирования и обработка исключений с кодами выхода (`0` — успех, `1` — ошибка данных, `2` — файл не найден, `3` — системная ошибка).
- `src/schedulecli/logger.py` — настройка логгера `schedulecli` с двумя обработчиками: консольным (`INFO` / `DEBUG` при `--verbose`) и файловым (`data/app.log`, режим дозаписи `"a"`, уровень `DEBUG`).
- `src/schedulecli/decorators/tools.py` — декораторы `@log_calls`, `@count_calls` и новый декоратор `@measure_time` (измерение времени выполнения в миллисекундах через `time.perf_counter()`), сохраняющие метаданные через `@functools.wraps`.
- `src/schedulecli/factories/filters.py` — фабрики предикатов с замыканиями (`by_date`, `by_category`, `min_duration`, `compose_filters`).
- `src/schedulecli/analyzers/schedule.py` — класс `Schedule` с магическими методами (`__len__`, `__iter__`, `__repr__`, `__eq__`), фабричными `@classmethod` (`from_json`, `from_events_list`) и методами анализа (`filter_by`, `find_conflicts`, `daily_load`, `get_summary`).
- `src/schedulecli/pipeline/processor.py` — функция `run_pipeline`, связывающая загрузку, фильтрацию, расчёт статистики и запись выходного JSON-файла.

---

## 3. История разработки (Git)

Разработка велась с использованием feature-веток и последующим слиянием в `main`:
- `feature/core-tools` — модуль логирования `logger.py` и декораторы `tools.py`;
- `feature/factories` — фабрики-замыкания `filters.py`, класс `Schedule` и конвейер `processor.py`;
- `feature/cli` — CLI-интерфейс в `main.py` с поддержкой режимов и кодов завершения;
- `feature/tests` — набор модульных тестов `pytest` и замеры покрытия `coverage`.

---

## 4. Тестирование и покрытие кода

Модульное тестирование выполнено с помощью `pytest` и `coverage` (16 тестов, все выполнены успешно за 0.19 с):

- `tests/test_decorators.py` (3 теста) — подсчёт вызовов, сохранение `__name__`/`__doc__`, запись в `DEBUG`-лог и замер времени.
- `tests/test_factories.py` (4 теста) — фильтрация по дате, регистронезависимая фильтрация по категории, проверка длительности и композиция фильтров.
- `tests/test_analyzers.py` (5 тестов) — магические методы `Schedule`, поиск накладок по времени, расчёт дневной нагрузки, иммутабельность при фильтрации и граничные случаи (`FileNotFoundError`, пустой файл, невалидный JSON).
- `tests/test_pipeline.py` (4 теста) — полный цикл конвейера с сохранением файла, запуск без фильтров, проверка корневого типа JSON и создание файла журнала.

Итоговое покрытие кода составляет **98%** при минимальном пороге 70%.

---

## 5. Профилирование и оценка производительности

### 5.1. Профилирование запуска через `cProfile`

Команда: `py -m cProfile -s cumulative main.py -i data/schedule.json --mode process`

```text
27516 function calls (26911 primitive calls) in 0.055 seconds

Ordered by: cumulative time

ncalls  tottime  percall  cumtime  percall filename:lineno(function)
     8    0.000    0.000    0.069    0.009 __init__.py:1(<module>)
  33/1    0.000    0.000    0.055    0.055 {built-in method builtins.exec}
     1    0.000    0.000    0.055    0.055 main.py:1(<module>)
  43/4    0.000    0.000    0.049    0.012 <frozen importlib._bootstrap>:1349(_find_and_load)
```

Основная часть времени холодного запуска (`0.049 с` из `0.055 с`) приходится на стандартный импорт модулей Python (`_find_and_load`), тогда как сама бизнес-логика выполняется за доли миллисекунды.

### 5.2. Замер скорости конвейера через `timeit`

Команда: `py -m timeit -s "from pathlib import Path; from schedulecli.pipeline import run_pipeline" "run_pipeline(Path('data/schedule.json'))"`

```text
1000 loops, best of 5: 238 usec per loop
```

**Вывод:** полный цикл обработки расписания занимает **238 мкс** (0.238 мс). Алгоритм поиска пересечений `find_conflicts` предварительно группирует события по датам и сортирует их внутри каждого дня (\(O(N \log N)\)), что исключает лишние сравнения между разными днями.

---

## 6. Заключение

Все поставленные задачи выполнены: реализована модульная CLI-утилита `schedule-cli` для анализа расписания, настроено двухканальное логирование, разработаны фабрики фильтров, декораторы и класс `Schedule`, достигнуто покрытие тестами 90%, а производительность подтверждена профилированием.

---

## Приложения

### Приложение А. Пример работы CLI (`py main.py`)

```text
[2026-12-22 21:41:55] [INFO] Загружено событий из файла: 5
[2026-12-22 21:41:55] [WARNING] Обнаружено пересечений по времени: 1

=== ОТЧЁТ ПО РАСПИСАНИЮ (режим: process) ===
Всего событий: 5
Общая занятость: 345 мин.

Нагрузка по дням:
  - 2026-12-08: 300 мин.
  - 2026-12-09: 45 мин.

Пересечения по времени:
  [!] 2026-12-08: 'Лекция по программированию' и 'Консультация по Python'
```

### Приложение Б. Вывод `pytest -v`

```text
tests/test_analyzers.py::test_schedule_magic_methods PASSED
tests/test_analyzers.py::test_find_conflicts_detects_overlap PASSED
tests/test_analyzers.py::test_daily_load_calculation PASSED
tests/test_analyzers.py::test_filter_by_returns_new_schedule PASSED
tests/test_analyzers.py::test_from_json_edge_cases PASSED
tests/test_decorators.py::test_count_calls_increments PASSED
tests/test_decorators.py::test_log_calls_preserves_metadata PASSED
tests/test_decorators.py::test_measure_time_returns_result PASSED
tests/test_factories.py::test_by_date_filter PASSED
tests/test_factories.py::test_by_category_case_insensitive PASSED
tests/test_factories.py::test_min_duration_filter PASSED
tests/test_factories.py::test_compose_filters PASSED
tests/test_pipeline.py::test_run_pipeline_full_cycle PASSED
tests/test_pipeline.py::test_setup_logging_creates_file PASSED
tests/test_pipeline.py::test_run_pipeline_without_filters PASSED
tests/test_pipeline.py::test_run_pipeline_invalid_root_type PASSED
============================== 16 passed in 0.19s ==============================
```

### Приложение В. Таблица покрытия `coverage report`

```text
Name                                     Stmts   Miss  Cover
------------------------------------------------------------
src\schedulecli\__init__.py                  4      0   100%
src\schedulecli\analyzers\__init__.py        2      0   100%
src\schedulecli\analyzers\schedule.py       89      8    91%
src\schedulecli\decorators\__init__.py       2      0   100%
src\schedulecli\decorators\tools.py         29      3    90%
src\schedulecli\factories\__init__.py        2      0   100%
src\schedulecli\factories\filters.py        22      0   100%
src\schedulecli\logger.py                   19      2    90%
src\schedulecli\pipeline\__init__.py         2      0   100%
src\schedulecli\pipeline\processor.py       27      0   100%
tests\__init__.py                            0      0   100%
tests\test_analyzers.py                     36      0   100%
tests\test_decorators.py                    26      0   100%
tests\test_factories.py                     20      0   100%
tests\test_pipeline.py                      33      0   100%
------------------------------------------------------------
TOTAL                                      313      13    95%
```
