import json
from typing import Any, Dict, List

import pytest

from src.phone_search_services import search_phone_transactions


def test_search_phone_transactions_found() -> None:
    """Проверка успешного поиска транзакций с номерами."""
    mock_transactions: List[Dict[str, Any]] = [
        {"id": 1, "description": "Оплата по номеру +7 900 123-45-67"},
        {"id": 2, "description": "Перевод маме"},
        {"id": 3, "description": "Пополнение счета 89112223344"},
    ]

    result_json = search_phone_transactions(mock_transactions)
    result_data = json.loads(result_json)

    assert len(result_data) == 2
    assert result_data[0]["id"] == 1
    assert result_data[1]["id"] == 3


def test_search_phone_transactions_empty() -> None:
    """Проверка работы с пустым списком."""
    empty_list: List[Dict[str, Any]] = []
    assert search_phone_transactions(empty_list) == "[]"


def test_search_phone_transactions_no_matches() -> None:
    """Проверка случая, когда номеров в описании нет."""
    mock_transactions: List[Dict[str, Any]] = [{"id": 4, "description": "Обычная покупка"}]
    result_json = search_phone_transactions(mock_transactions)
    assert result_json == "[]"


def test_search_phone_transactions_invalid_types(caplog: pytest.LogCaptureFixture) -> None:
    """Проверка устойчивости, если description отсутствует или не строка."""
    mock_transactions: List[Dict[str, Any]] = [{"id": 5}, {"id": 6, "description": None}]
    assert search_phone_transactions(mock_transactions) == "[]"
