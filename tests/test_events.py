import json
from datetime import datetime
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from src.events_page import get_events_page_json


@pytest.fixture
def mock_events_df() -> pd.DataFrame:
    """Фикстура с данными для проверки Топ-7 и типов операций."""
    categories = [f"Cat_{i}" for i in range(10)]
    amounts = [-100.0] * 10

    data = {
        "Дата операции": [pd.Timestamp("2021-12-15")] * 12,
        "Сумма операции": amounts + [500.0, -200.0],
        "Категория": categories + ["Зарплата", "Переводы"],
        "Номер карты": ["*1234"] * 12,
    }
    return pd.DataFrame(data)


@patch("src.events_page.get_stock_prices")
@patch("src.events_page.get_currency_rates")
@patch("src.events_page.get_user_settings")
@patch("src.events_page.load_and_filter_data")
def test_get_events_page_json_logic(
    mock_load_data: MagicMock,
    mock_settings: MagicMock,
    mock_currencies: MagicMock,
    mock_stocks: MagicMock,
    mock_events_df: pd.DataFrame,
) -> None:
    """Тест группировки Топ-7 + Остальное и разделения потоков."""
    mock_load_data.return_value = mock_events_df
    mock_settings.return_value = {"user_currencies": [], "user_stocks": []}
    mock_currencies.return_value = []
    mock_stocks.return_value = []

    result = json.loads(get_events_page_json("2021-12-31 23:59:59", range_type="M"))

    assert result["expenses"]["total_amount"] == 1200
    assert len(result["expenses"]["main"]) == 8
    assert result["expenses"]["main"][-1]["category"] == "Остальное"
    assert result["expenses"]["main"][-1]["amount"] == 300
    assert result["expenses"]["transfers_and_cash"][0]["category"] == "Переводы"
    assert result["income"]["main"][0]["category"] == "Зарплата"


@pytest.mark.parametrize(
    "range_type, expected_start",
    [
        ("W", datetime(2021, 12, 27, 0, 0, 0)),
        ("M", datetime(2021, 12, 1, 0, 0, 0)),
        ("Y", datetime(2021, 1, 1, 0, 0, 0)),
        ("ALL", datetime.min),
    ],
)
@patch("src.events_page.load_and_filter_data")
@patch("src.events_page.get_user_settings")
@patch("src.events_page.get_currency_rates")
@patch("src.events_page.get_stock_prices")
def test_date_ranges(
    mock_stocks: MagicMock,
    mock_currencies: MagicMock,
    mock_settings: MagicMock,
    mock_load_data: MagicMock,
    range_type: str,
    expected_start: datetime,
) -> None:
    """Тест правильности вычисления начальной даты для разных диапазонов."""
    empty_df = pd.DataFrame(columns=["Дата операции", "Сумма операции", "Категория"])
    mock_load_data.return_value = empty_df
    mock_settings.return_value = {}
    mock_currencies.return_value = []
    mock_stocks.return_value = []

    get_events_page_json("2021-12-31 12:00:00", range_type=range_type)

    called_start_date = mock_load_data.call_args[0][1]
    assert called_start_date == expected_start
