import json
from datetime import datetime

import pandas as pd
import pytest

from src.reports import report_to_file, spending_by_category
from src.services import simple_search
from src.utils import format_date, read_transactions, to_jsonable
from src.views import (
    get_cards,
    get_currency_rates,
    get_greeting,
    get_stock_prices,
    get_top_transactions,
    main_page,
)


@pytest.fixture
def transactions() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Дата операции": pd.to_datetime(
                [
                    "2021-12-01 10:00:00",
                    "2021-12-10 10:00:00",
                    "2021-12-20 10:00:00",
                    "2021-11-01 10:00:00",
                    "2021-06-01 10:00:00",
                ]
            ),
            "Номер карты": ["*1111", "*1111", "*2222", "*1111", "*1111"],
            "Статус": ["OK", "OK", "OK", "OK", "FAILED"],
            "Сумма платежа": [-100.0, -50.0, -200.0, 1000.0, -30.0],
            "Категория": [
                "Супермаркеты",
                "Супермаркеты",
                "Переводы",
                "Пополнение",
                "Супермаркеты",
            ],
            "Описание": [
                "Магнит",
                "Лента",
                "Перевод Валерий А.",
                "Зарплата",
                "Колхоз",
            ],
        }
    )


def test_greeting_boundaries() -> None:
    assert get_greeting(datetime(2021, 1, 1, 6, 0)) == "Доброе утро"
    assert get_greeting(datetime(2021, 1, 1, 12, 0)) == "Добрый день"
    assert get_greeting(datetime(2021, 1, 1, 18, 0)) == "Добрый вечер"
    assert get_greeting(datetime(2021, 1, 1, 23, 0)) == "Доброй ночи"


def test_cards(transactions: pd.DataFrame) -> None:
    cards = get_cards(transactions)
    assert cards[0] == {
        "last_digits": "1111",
        "total_spent": 150.0,
        "cashback": 1.5,
    }
    assert cards[1]["last_digits"] == "2222"
    assert cards[1]["total_spent"] == 200.0


def test_top_transactions(transactions: pd.DataFrame) -> None:
    top = get_top_transactions(transactions, limit=3)
    assert len(top) == 3
    assert top[0]["amount"] == 1000.0
    assert top[0]["date"] == "01.11.2021"


def test_main_page(transactions: pd.DataFrame) -> None:
    result = main_page(
        "2021-12-31 23:59:59",
        transactions=transactions,
        settings={"user_currencies": ["USD"], "user_stocks": ["AAPL"]},
        currency_fetcher=lambda currencies: [{"currency": "USD", "rate": 76.0}],
        stock_fetcher=lambda stocks: [{"stock": "AAPL", "price": 150.0}],
    )
    assert result["greeting"] == "Доброй ночи"
    assert result["cards"]
    assert result["top_transactions"]
    assert result["currency_rates"] == [{"currency": "USD", "rate": 76.0}]
    assert result["stock_prices"] == [{"stock": "AAPL", "price": 150.0}]


def test_currency_rates_success() -> None:
    class Response:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {"rates": {"USD": 0.013, "EUR": 0.012}}

    def requester(url: str, timeout: int) -> Response:
        return Response()

    rates = get_currency_rates(["USD", "EUR", "RUB"], requester=requester)
    assert rates == [
        {"currency": "USD", "rate": 76.92},
        {"currency": "EUR", "rate": 83.33},
        {"currency": "RUB", "rate": 1.0},
    ]


def test_currency_rates_error() -> None:
    def requester(url: str, timeout: int) -> None:
        raise RuntimeError("network")

    assert get_currency_rates(["USD"], requester=requester) == []


def test_stock_prices_success() -> None:
    class Response:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {
                "chart": {
                    "result": [
                        {
                            "meta": {"regularMarketPrice": 150.12},
                            "indicators": {"quote": [{"close": [150.12]}]},
                        }
                    ]
                }
            }

    def requester(url: str, **kwargs) -> Response:
        return Response()

    assert get_stock_prices(["AAPL"], requester=requester) == [
        {"stock": "AAPL", "price": 150.12}
    ]


def test_stock_prices_error() -> None:
    def requester(url: str, timeout: int) -> None:
        raise RuntimeError("network")

    assert get_stock_prices(["AAPL"], requester=requester) == []


def test_simple_search(transactions: pd.DataFrame) -> None:
    result = simple_search(transactions, "магнит")
    assert len(result) == 1
    assert result[0]["Категория"] == "Супермаркеты"
    assert simple_search(transactions, "") == []


def test_spending_by_category(transactions: pd.DataFrame, tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    result = spending_by_category(transactions, "Супермаркеты", "31.12.2021")
    assert len(result) == 2
    assert result["Сумма платежа"].sum() == 150.0
    assert (tmp_path / "spending_by_category.json").exists()


def test_report_decorator_with_filename(tmp_path) -> None:
    target = tmp_path / "result.json"

    @report_to_file(filename=str(target))
    def report() -> dict:
        return {"value": 1}

    assert report() == {"value": 1}
    assert json.loads(target.read_text(encoding="utf-8")) == {"value": 1}


def test_utils_helpers(transactions: pd.DataFrame) -> None:
    assert format_date("2021-12-31 10:00:00") == "31.12.2021"
    assert to_jsonable({"date": pd.Timestamp("2021-12-31")}) == {
        "date": "2021-12-31T00:00:00"
    }
    assert read_transactions
