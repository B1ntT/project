# Отчет по проекту семестра — «Трекер самолётов»

Бутрин Мирослав — «Разработка на Python», 2 курс — 20.12.2026

**Ссылка на артефакт:** https://github.com/B1ntT/project/tree/coursework-air-tracker  
**README проекта:** https://github.com/B1ntT/project/blob/coursework-air-tracker/README.md  
**Репозиторий:** https://github.com/B1ntT/project

## 1. Краткое описание проекта

«Трекер самолётов» — консольное Python-приложение, которое получает координаты выбранной страны через Nominatim, запрашивает состояния самолётов в её воздушном пространстве через OpenSky Network, преобразует ответ API в объекты `Aeroplane`, сохраняет данные в JSON-файл и выводит топ N самолётов по высоте с возможностью фильтрации по стране регистрации.

## 2. Что было сделано

### 2.1. Интеграция с API (`src/api.py`)

- Создан абстрактный класс `AeroplaneAPI` с методами `get_bounding_box(country)` и `get_aeroplanes(country)`.
- Реализован класс `OpenSkyAPI`: запрос координат страны к `nominatim.openstreetmap.org/search`, получение `boundingbox` и запрос состояний самолётов к `opensky-network.org/api/states/all` с параметрами `lamin`, `lamax`, `lomin`, `lomax`.
- Запросы выполняются через `requests.Session` с таймаутом 20 секунд; ошибки сети и API преобразуются в понятное исключение `ExternalAPIError`.

### 2.2. Модель самолёта (`src/models.py`)

- Создан frozen dataclass `Aeroplane` с атрибутами: `icao24`, `callsign`, `origin_country`, `velocity`, `altitude`, `on_ground`.
- Добавлена валидация: `icao24` и страна регистрации не могут быть пустыми, скорость и высота не могут быть отрицательными.
- Реализованы сравнение самолётов через `@total_ordering` (`__lt__` по скорости и высоте), метод `compare_altitude`, сериализация `to_dict` и преобразование сырого ответа OpenSky `cast_to_object_list`.

### 2.3. Хранилище (`src/storage.py`)

- Создан абстрактный класс `AeroplaneStorage` с методами `add_aeroplane`, `get_aeroplanes` и `delete_aeroplane`.
- Реализован `JSONSaver`: загрузка и сохранение файла `aeroplanes.json`, добавление самолёта с заменой записи по `icao24`, удаление, фильтрация `get_aeroplanes` по стране регистрации, позывному и минимальной высоте.

### 2.4. Консольный интерфейс (`src/main.py`)

- Реализован разбор аргументов через `argparse`: `--country`, `--top` (по умолчанию 5), `--registration-country`, `--output`.
- Функция `collect()` получает данные из API, превращает их в объекты `Aeroplane` и сохраняет через `JSONSaver`; `top_by_altitude()` сортирует самолёты по высоте и берёт top N.
- Если страна не передана аргументом, программа запрашивает её в интерактивном режиме; ошибки API обрабатываются без падения программы, результат выводится в JSON.

### 2.5. Тесты и качество кода

- `tests/test_air_tracker.py` — 7 тестов pytest, проверяют работу API-клиента, модели `Aeroplane`, `JSONSaver` и консольных функций; реальные запросы к сети не используются.
- `pytest`: 7 passed; `flake8`, `mypy` и `isort --check-only` проходят без ошибок.

## 3. Как работает проект

1. Пользователь запускает программу с названием страны и количеством самолётов: `python src/main.py --country Spain --top 5`.
2. `OpenSkyAPI.get_bounding_box()` получает через Nominatim координаты страны (south, north, west, east).
3. `OpenSkyAPI.get_aeroplanes()` запрашивает у OpenSky Network состояния самолётов в этом прямоугольнике.
4. `Aeroplane.cast_to_object_list()` преобразует ответ API в список объектов `Aeroplane` с валидацией полей.
5. `JSONSaver` сохраняет полученные самолёты в файл `aeroplanes.json`.
6. При указании `--registration-country` список фильтруется по стране регистрации; `top_by_altitude()` сортирует самолёты по высоте и оставляет top N.
7. Отфильтрованный и отсортированный список выводится в консоль в формате JSON.

## 4. Запуск и проверка

```bash
python src/main.py --country Spain --top 5
python src/main.py --country Spain --top 5 --registration-country Spain
pytest -q
flake8 src tests
mypy src
isort --check-only src tests
```

Для работы основной команды нужен доступ в интернет к Nominatim и OpenSky Network; тесты используют подмену запросов и проходят без сети.

## 5. Результат

Реализовано полноценное консольное приложение с интеграцией двух внешних API, ООП-моделью с валидацией и сравнением, JSON-хранилищем, обработкой ошибок, CLI и тестами. Проект демонстрирует навыки Python, requests, ООП, работы с JSON и pytest.

**Ссылка на артефакт:** https://github.com/B1ntT/project/tree/coursework-air-tracker
