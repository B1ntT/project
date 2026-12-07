from unittest.mock import Mock, patch

import pytest

from src.external_api import convert_to_rub


def transaction(amount: str, code: str) -> dict:
    return {
        "operationAmount": {
            "amount": amount,
            "currency": {"name": code, "code": code},
        }
    }


def test_convert_rub_without_api_call() -> None:
    with patch("src.external_api.requests.get") as request:
        assert convert_to_rub(transaction("100.50", "RUB")) == 100.5
        request.assert_not_called()


@pytest.mark.parametrize(
    ("code", "result"),
    [("USD", 9000.0), ("EUR", 10000.0)],
)
def test_convert_currency_with_api(code: str, result: float) -> None:
    response = Mock()
    response.json.return_value = {"result": result}
    with patch(
        "src.external_api.requests.get", return_value=response
    ) as request:
        assert convert_to_rub(transaction("100", code)) == result
        request.assert_called_once()
        response.raise_for_status.assert_called_once()


def test_convert_unsupported_currency() -> None:
    with pytest.raises(ValueError):
        convert_to_rub(transaction("10", "GBP"))


def test_convert_flat_transaction_shape() -> None:
    value = {"amount": "10", "currency": "RUB"}
    assert convert_to_rub(value) == 10.0
