import json
from typing import Any, Dict, List

import pytest

from src.cashbank_service import analyze_cashback_categories


@pytest.fixture
def transactions_data() -> List[Dict[str, Any]]:
    """Фикстура с тестовыми данными из примера пользователя."""
    return [
        {
            "Дата операции": "31.12.2021 16:44:00",
            "Статус": "OK",
            "Сумма операции": "-160,89",
            "Категория": "Супермаркеты",
        },
        {
            "Дата операции": "31.12.2021 01:23:42",
            "Статус": "OK",
            "Сумма операции": -564.00,
            "Категория": "Различные товары",
        },
        {"Дата операции": "31.12.2021 00:12:53", "Статус": "OK", "Сумма операции": -800.00, "Категория": "Переводы"},
        {"Дата операции": "30.12.2021 17:50:30", "Статус": "OK", "Сумма операции": 5046.00, "Категория": "Пополнения"},
        {
            "Дата операции": "29.12.2021 22:32:24",
            "Статус": "OK",
            "Сумма операции": "-1411,40",
            "Категория": "Ж/д билеты",
        },
        {"Дата операции": "01.01.2022 10:00:00", "Статус": "OK", "Сумма операции": -1000.00, "Категория": "Фастфуд"},
    ]


def test_successful_analysis(transactions_data: List[Dict[str, Any]]) -> None:
    """Проверка правильности расчета кешбэка за декабрь 2021."""
    result_json = analyze_cashback_categories(transactions_data, 2021, 12)
    result = json.loads(result_json)

    assert result["Ж/д билеты"] == 70
    assert result["Различные товары"] == 25
    assert result["Супермаркеты"] == 5
    assert len(result) == 3


def test_ignored_categories(transactions_data: List[Dict[str, Any]]) -> None:
    """Проверка, что переводы и пополнения не учитываются."""
    result_json = analyze_cashback_categories(transactions_data, 2021, 12)
    result = json.loads(result_json)

    assert "Переводы" not in result
    assert "Пополнения" not in result


def test_wrong_status() -> None:
    """Проверка, что транзакции со статусом не 'OK' игнорируются."""
    data = [{"Дата операции": "31.12.2021 12:00:00", "Статус": "FAILED", "Сумма операции": -1000, "Категория": "Кино"}]
    result = json.loads(analyze_cashback_categories(data, 2021, 12))
    assert result == {}


def test_invalid_date_format() -> None:
    """Проверка устойчивости к неверному формату даты."""
    data = [{"Дата операции": "неправильная дата", "Статус": "OK", "Сумма операции": -1000, "Категория": "Кино"}]
    result = json.loads(analyze_cashback_categories(data, 2021, 12))
    assert result == {}


def test_empty_data() -> None:
    """Проверка работы с пустым списком."""
    assert analyze_cashback_categories([], 2021, 12) == "{}"


@pytest.mark.parametrize("year, month, expected_count", [(2021, 12, 3), (2022, 1, 1), (2020, 5, 0)])
def test_different_periods(
    transactions_data: List[Dict[str, Any]], year: int, month: int, expected_count: int
) -> None:
    """Параметризованный тест для разных периодов."""
    result = json.loads(analyze_cashback_categories(transactions_data, year, month))
    assert len(result) == expected_count
