import pandas as pd
import pytest

from src.spending_reports_day_week import spending_by_weekday


@pytest.fixture
def transactions_data() -> pd.DataFrame:
    """Фикстура с тестовыми транзакциями."""
    return pd.DataFrame(
        {
            "Дата операции": [
                "31.12.2021 12:00:00",
                "24.12.2021 10:00:00",
                "23.12.2021 15:00:00",
                "01.06.2021 12:00:00",
                "01.01.2022 12:00:00",
            ],
            "Сумма операции": [-100.0, -300.0, -500.0, -9999.0, -8888.0],
        }
    )


def test_average_calculation(transactions_data: pd.DataFrame) -> None:
    """Проверка правильности вычисления среднего арифметического."""
    result = spending_by_weekday(transactions_data, "31.12.2021 23:59:59")

    friday_avg = result.loc[result["День недели"] == "Friday", "Средние траты"].values[0]
    assert friday_avg == 200.0

    thursday_avg = result.loc[result["День недели"] == "Thursday", "Средние траты"].values[0]
    assert thursday_avg == 500.0


def test_date_range_filtering(transactions_data: pd.DataFrame) -> None:
    """Проверка, что транзакции вне 90-дневного окна игнорируются."""
    result = spending_by_weekday(transactions_data, "31.12.2021 23:59:59")

    assert len(result) == 2
    assert "Thursday" in result["День недели"].values
    assert "Friday" in result["День недели"].values


def test_days_order(transactions_data: pd.DataFrame) -> None:
    """Проверка правильной сортировки дней недели (Пн-Вс)."""
    result = spending_by_weekday(transactions_data, "31.12.2021 23:59:59")

    days_list = result["День недели"].tolist()
    assert days_list == ["Thursday", "Friday"]


def test_empty_dataframe() -> None:
    """Проверка поведения при пустом входном DataFrame."""
    empty_df = pd.DataFrame(columns=["Дата операции", "Сумма операции"])
    result = spending_by_weekday(empty_df, "31.12.2021 23:59:59")

    assert isinstance(result, pd.DataFrame)
    assert result.empty or len(result) == 0


def test_no_date_uses_current(transactions_data: pd.DataFrame) -> None:
    """Проверка работы функции без передачи даты."""
    result = spending_by_weekday(transactions_data)
    assert len(result) == 0
