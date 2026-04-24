from typing import Any, Dict, List

import pytest

from src.investment_service import investment_bank


@pytest.fixture
def transactions_sample() -> List[Dict[str, Any]]:
    """Фикстура с данными, имитирующими выписку из Excel."""
    return [
        {
            "Дата операции": "31.12.2021 16:44:00",
            "Статус": "OK",
            "Сумма операции": "-160,89",
            "Категория": "Супермаркеты",
        },
        {
            "Дата операции": "28.12.2021 18:24:24",
            "Статус": "OK",
            "Сумма операции": -210.00,
            "Категория": "Дом и ремонт",
        },
        {"Дата операции": "30.12.2021 22:22:03", "Статус": "OK", "Сумма операции": -20000.00, "Категория": "Переводы"},
        {
            "Дата операции": "29.12.2021 10:00:00",
            "Статус": "FAILED",
            "Сумма операции": -500.00,
            "Категория": "Фастфуд",
        },
        {"Дата операции": "01.01.2022 12:00:00", "Статус": "OK", "Сумма операции": -101.00, "Категория": "Аптеки"},
    ]


def test_investment_bank_standard_limit(transactions_sample: List[Dict[str, Any]]) -> None:
    """Тест округления с порогом 50 ₽ за декабрь 2021."""
    result = investment_bank("2021-12", transactions_sample, 50)
    assert result == 79.11


def test_investment_bank_limit_100(transactions_sample: List[Dict[str, Any]]) -> None:
    """Тест округления с порогом 100 ₽ за декабрь 2021."""
    result = investment_bank("2021-12", transactions_sample, 100)
    assert result == 129.11


def test_investment_bank_no_data_for_month(transactions_sample: List[Dict[str, Any]]) -> None:
    """Тест для месяца, в котором нет подходящих операций."""
    result = investment_bank("2020-05", transactions_sample, 50)
    assert result == 0.0


def test_investment_bank_exact_sum() -> None:
    """Тест случая, когда сумма уже кратна порогу (накопление 0)."""
    data = [{"Дата операции": "10.10.2021 10:00:00", "Статус": "OK", "Сумма операции": -100.00, "Категория": "Кино"}]
    assert investment_bank("2021-10", data, 50) == 0.0
    assert investment_bank("2021-10", data, 100) == 0.0


def test_investment_bank_invalid_date() -> None:
    """Тест устойчивости к битым датам."""
    data = [{"Дата операции": "invalid date", "Статус": "OK", "Сумма операции": -150.00, "Категория": "Кино"}]
    assert investment_bank("2021-10", data, 50) == 0.0


@pytest.mark.parametrize(
    "amount, limit, expected",
    [
        ("-10,01", 10, 9.99),  # 10.01 -> 20.0
        ("-99,99", 100, 0.01),  # 99.99 -> 100.0
        ("-50,00", 50, 0.0),  # Ровно 50
        ("-0,01", 50, 49.99),  # Минимальная трата
    ],
)
def test_math_rounding_logic(amount: str, limit: int, expected: float) -> None:
    """Параметризованный тест математики округления."""
    data = [{"Дата операции": "01.01.2021 12:00:00", "Статус": "OK", "Сумма операции": amount, "Категория": "Тест"}]
    assert investment_bank("2021-01", data, limit) == expected
