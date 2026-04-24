import pandas as pd
import pytest

from src.spending_working_weekend_expenses import spending_by_workday


@pytest.fixture
def workday_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Дата операции": [
                "27.12.2021 12:00:00",
                "28.12.2021 12:00:00",
                "25.12.2021 12:00:00",
                "26.12.2021 12:00:00",
            ],
            "Сумма операции": [-100.0, -200.0, -500.0, -500.0],
        }
    )


def test_workday_calculation(workday_data: pd.DataFrame) -> None:
    """Проверка правильности разделения и усреднения трат."""
    result = spending_by_workday(workday_data, "31.12.2021 23:59:59")

    work_avg = result.loc[result["Тип дня"] == "Рабочий день", "Средние траты"].values[0]
    assert work_avg == 150.0

    weekend_avg = result.loc[result["Тип дня"] == "Выходной", "Средние траты"].values[0]
    assert weekend_avg == 500.0


def test_only_workdays(workday_data: pd.DataFrame) -> None:
    """Проверка случая, когда в данных только рабочие дни."""
    only_work = workday_data.iloc[:2]
    result = spending_by_workday(only_work, "31.12.2021 23:59:59")

    assert len(result) == 1
    assert result.iloc[0]["Тип дня"] == "Рабочий день"


def test_empty_input() -> None:
    """Проверка на пустом датафрейме."""
    df = pd.DataFrame(columns=["Дата операции", "Сумма операции"])
    result = spending_by_workday(df)
    assert result.empty
