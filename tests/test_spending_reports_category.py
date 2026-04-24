import pandas as pd
import pytest

from src.spending_reports_category import spending_by_category


@pytest.fixture
def sample_transactions() -> pd.DataFrame:
    """Создает тестовый набор данных."""
    data = {
        "Дата операции": [
            "31.12.2021 16:44:00",
            "31.12.2021 01:23:42",
            "30.11.2021 12:00:00",
            "30.10.2021 12:00:00",
            "30.08.2021 12:00:00",
        ],
        "Категория": ["Супермаркеты", "Различные товары", "Супермаркеты", "Супермаркеты", "Супермаркеты"],
        "Сумма операции": [-160.89, -564.00, -100.00, -200.00, -500.00],
    }
    return pd.DataFrame(data)


def test_spending_by_category_filter(sample_transactions: pd.DataFrame) -> None:
    """Проверка фильтрации по категории."""
    result = spending_by_category(sample_transactions, "Различные товары", "31.12.2021 23:59:59")

    assert len(result) == 1
    assert result.iloc[0]["Категория"] == "Различные товары"
    assert result.iloc[0]["Сумма операции"] == -564.00


def test_spending_by_category_date_range(sample_transactions: pd.DataFrame) -> None:
    """Проверка периода в 3 месяца (90 дней)."""
    result = spending_by_category(sample_transactions, "Супермаркеты", "31.12.2021 23:59:59")

    assert len(result) == 3
    assert -500.00 not in result["Сумма операции"].values


def test_spending_by_category_empty_result(sample_transactions: pd.DataFrame) -> None:
    """Проверка случая, когда совпадений нет."""
    result = spending_by_category(sample_transactions, "Аптеки", "31.12.2021 23:59:59")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0


def test_spending_by_category_no_date_provided(sample_transactions: pd.DataFrame) -> None:
    """Проверка работы функции без передачи даты (используется текущая)."""
    result = spending_by_category(sample_transactions, "Супермаркеты")

    assert len(result) == 0
