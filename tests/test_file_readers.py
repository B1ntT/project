from unittest.mock import Mock, patch

from src.file_readers import (
    read_csv_transactions,
    read_excel_transactions,
)


def test_read_csv_transactions_uses_pandas() -> None:
    frame = Mock()
    frame.to_dict.return_value = [{"id": 1, "amount": "100"}]
    with patch("src.file_readers.pd.read_csv", return_value=frame) as reader:
        result = read_csv_transactions("transactions.csv")
    assert result == [{"id": 1, "amount": "100"}]
    reader.assert_called_once_with("transactions.csv")
    frame.to_dict.assert_called_once_with(orient="records")


def test_read_csv_transactions_returns_empty_on_error() -> None:
    with patch("src.file_readers.pd.read_csv", side_effect=OSError("missing")):
        assert read_csv_transactions("missing.csv") == []


def test_read_excel_transactions_uses_pandas() -> None:
    frame = Mock()
    frame.to_dict.return_value = [{"id": 2, "amount": "200"}]
    with patch("src.file_readers.pd.read_excel", return_value=frame) as reader:
        result = read_excel_transactions("transactions.xlsx")
    assert result == [{"id": 2, "amount": "200"}]
    reader.assert_called_once_with("transactions.xlsx")


def test_read_excel_transactions_returns_empty_on_error() -> None:
    with patch(
        "src.file_readers.pd.read_excel", side_effect=ValueError("bad")
    ):
        assert read_excel_transactions("bad.xlsx") == []
