"""Точка входа приложения для анализа банковских операций."""

import argparse
import json
from datetime import datetime

from src.reports import spending_by_category
from src.services import simple_search
from src.utils import read_transactions
from src.views import DATA_FILE, main_page


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Анализ банковских операций")
    parser.add_argument(
        "--date",
        default=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        help="Дата и время в формате YYYY-MM-DD HH:MM:SS",
    )
    parser.add_argument("--search", help="Строка для простого поиска")
    parser.add_argument("--category", help="Категория для отчёта")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.search:
        found = simple_search(read_transactions(DATA_FILE), args.search)
        print(json.dumps(found, ensure_ascii=False, indent=2))
        return
    if args.category:
        report = spending_by_category(read_transactions(DATA_FILE), args.category, args.date)
        if hasattr(report, "to_string"):
            print(report.to_string(index=False))
        return
    print(json.dumps(main_page(args.date), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
