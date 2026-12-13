# Приложение для анализа банковских операций

Курсовая работа по Python: анализ Excel-выгрузки операций.

## Выбранные задачи

- веб-страница «Главная»;
- сервис «Простой поиск»;
- отчёт «Траты по категории».

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.main --date "2021-12-31 23:59:59"
python -m src.main --search "Перевод"
python -m src.main --category "Супермаркеты" --date "31.12.2021"
```

## Данные и API

- транзакции: `data/operations.xlsx`;
- валюты: exchangerate-api.com;
- акции: stooq.com;
- настройки: `user_settings.json`.

## Проверки

```bash
pytest --cov=src --cov-report=term-missing
flake8 src tests
mypy src
isort --check-only src tests
```
