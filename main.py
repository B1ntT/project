from pathlib import Path

from src.file_readers import read_csv_transactions, read_excel_transactions
from src.processing import filter_by_state, sort_by_date
from src.search import process_bank_search
from src.utils import read_json_file


def load_transactions(choice: str) -> list[dict]:
    if choice == "1":
        return read_json_file(Path("data/operations.json"))
    if choice == "2":
        return read_csv_transactions(Path("data/transactions.csv"))
    if choice == "3":
        return read_excel_transactions(Path("data/transactions.xlsx"))
    return []


def is_ruble(transaction: dict) -> bool:
    amount = transaction.get("operationAmount", transaction)
    currency = amount.get("currency", {})
    return currency.get("code") == "RUB"


def main() -> None:
    """Запускает консольную работу с банковскими транзакциями."""
    print(
        "Привет! Добро пожаловать в программу работы "
        "с банковскими транзакциями."
    )
    print("Выберите источник данных: 1 - JSON, 2 - CSV, 3 - XLSX")
    choice = input("Пользователь: ").strip()
    transactions = load_transactions(choice)
    if not transactions:
        print(
            "Не найдено ни одной транзакции, подходящей "
            "под ваши условия фильтрации"
        )
        return
    status = input("Введите статус: ").strip().upper()
    transactions = filter_by_state(transactions, status)
    sort_answer = input(
        "Отсортировать операции по дате? Да/Нет: "
    ).strip().lower()
    if sort_answer == "да":
        direction = input("По возрастанию или по убыванию? ").strip().lower()
        reverse = direction != "по возрастанию"
        transactions = sort_by_date(transactions, reverse=reverse)
    rub_answer = input(
        "Выводить только рублевые транзакции? Да/Нет: "
    ).strip().lower()
    if rub_answer == "да":
        transactions = [item for item in transactions if is_ruble(item)]
    search_answer = input(
        "Фильтровать по слову в описании? Да/Нет: "
    ).strip().lower()
    if search_answer == "да":
        query = input("Введите слово: ").strip()
        transactions = process_bank_search(transactions, query)
    print("Распечатываю итоговый список транзакций...")
    print(f"Всего банковских операций в выборке: {len(transactions)}")
    for item in transactions:
        print(item.get("date", ""), item.get("description", ""))
        print(f"Сумма: {item.get('operationAmount', {}).get('amount', '0')}")


if __name__ == "__main__":
    main()
