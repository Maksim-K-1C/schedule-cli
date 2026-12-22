"""CLI-точка входа для системы управления расписанием"""

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from schedulecli.logger import setup_logging  
from schedulecli.pipeline import run_pipeline  


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Система управления и анализа расписания (schedule-cli)",
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=Path("data/schedule.json"),
        help="Путь к входному JSON-файлу с расписанием (по умолчанию: data/schedule.json)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Путь для сохранения итогового JSON-отчёта (необязательно)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        type=str,
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы: process (полный конвейер), analyze (поиск накладок), stats (статистика)",
    )
    parser.add_argument(
        "-d",
        "--date",
        type=str,
        default=None,
        help="Фильтр по дате",
    )
    parser.add_argument(
        "-c",
        "--category",
        type=str,
        default=None,
        help="Фильтр по категории (например: учёба, работа, спорт)",
    )
    parser.add_argument(
        "--min-duration",
        type=int,
        default=None,
        help="Минимальная длительность события в минутах",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Включить подробный вывод отладочных логов",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=Path("data/app.log"),
        help="Путь к файлу журнала (по умолчанию: data/app.log)",
    )
    return parser.parse_args()


def print_summary(summary: dict, mode: str = "process") -> None:
    """Выводит результат в консоль в зависимости от выбранного режима"""
    print(f"\n=== Отчет по расписанию (режим: {mode}) ===")

    if mode in ("process", "stats"):
        print(f"Всего событий: {summary['total_events']}")
        print(f"Общая занятость: {summary['total_minutes']} мин.")
        print("\nНагрузка по дням:")
        if summary["daily_load_minutes"]:
            for date, mins in summary["daily_load_minutes"].items():
                print(f"  - {date}: {mins} мин.")
        else:
            print("  (нет данных)")

    if mode in ("process", "analyze"):
        print("\nПересечения по времени:")
        if summary["conflicts"]:
            for item in summary["conflicts"]:
                print(f"  [!] {item['date']}: '{item['first']}' и '{item['second']}'")
        else:
            print("  Пересечений не найдено.")


def main() -> int:
    """Главная функция запуска CLI-приложения"""
    args = parse_args()
    logger = setup_logging(log_file=args.log_file, verbose=args.verbose)

    try:
        summary = run_pipeline(
            input_path=args.input,
            output_path=args.output,
            date=args.date,
            category=args.category,
            min_dur=args.min_duration,
        )
        print_summary(summary, mode=args.mode)
        return 0
    except FileNotFoundError as exc:
        logger.error(f"Файл не найден: {exc}")
        return 2
    except ValueError as exc:
        logger.error(f"Ошибка данных: {exc}")
        return 1
    except Exception as exc: 
        logger.exception(f"Непредвиденная ошибка: {exc}")
        return 3


if __name__ == "__main__":
    sys.exit(main())
