# Трекер самолетов

Курсовая работа по Python: интеграция с Nominatim и OpenSky Network.

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/main.py --country Spain --top 5
```

Данные сохраняются в `aeroplanes.json`. Для поиска по стране регистрации
используйте аргумент `--registration-country`.

## Архитектура

- `src/api.py` — абстрактный клиент и реализация для Nominatim/OpenSky;
- `src/models.py` — модель `Aeroplane`, валидация и сравнение;
- `src/storage.py` — абстрактное хранилище и `JSONSaver`;
- `src/main.py` — консольный сценарий.

## Проверки

```bash
pytest --cov=src --cov-report=term-missing
flake8 src tests
mypy src
isort --check-only src tests
```
