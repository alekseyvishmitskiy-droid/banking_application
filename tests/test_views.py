import json
from datetime import datetime
from typing import Any
from unittest.mock import mock_open, patch

import numpy as np
import pandas as pd

from src.views import get_currency_rates, get_stock_prices, get_user_settings, load_and_filter_data


def test_get_user_settings() -> None:
    """Тест успешного чтения JSON-настроек."""
    mock_data = json.dumps({"user_currencies": ["USD"], "user_stocks": ["AAPL"]})
    with patch("builtins.open", mock_open(read_data=mock_data)):
        settings = get_user_settings()
        assert settings["user_currencies"] == ["USD"]
        assert settings["user_stocks"] == ["AAPL"]


@patch("requests.get")
def test_get_currency_rates_success(mock_get: Any) -> None:
    """Тест успешного получения курсов валют."""
    mock_get.return_value.json.return_value = {"rates": {"USD": 0.01}}
    currencies = ["USD"]
    result = get_currency_rates(currencies)

    assert len(result) == 1
    assert result[0]["currency"] == "USD"
    assert result[0]["rate"] == 100.0


@patch("requests.get")
def test_get_currency_rates_error(mock_get: Any) -> None:
    """Тест обработки ошибки API."""
    mock_get.side_effect = Exception("Network error")
    result = get_currency_rates(["USD"])
    assert result == []


@patch("os.getenv")
@patch("requests.get")
def test_get_stock_prices_success(mock_get: Any, mock_getenv: Any) -> None:
    """Тест успешного получения цен акций."""
    mock_getenv.return_value = "fake_key"
    mock_get.return_value.json.return_value = {"price": "150.50"}

    stocks = ["AAPL"]
    result = get_stock_prices(stocks)

    assert result[0]["stock"] == "AAPL"
    assert result[0]["price"] == 150.50


def test_load_and_filter_data(tmp_path: Any) -> None:
    """Тест загрузки и фильтрации данных из Excel."""
    file_path = tmp_path / "operations.xlsx"

    data = {
        "Дата операции": ["01.01.2021 10:00:00", "15.01.2021 10:00:00", "01.02.2021 10:00:00"],
        "Сумма операции": ["-160,89", "-64,00", "5000,00"],
    }
    pd.DataFrame(data).to_excel(file_path, index=False)

    start = datetime(2021, 1, 1)
    end = datetime(2021, 1, 20)

    df = load_and_filter_data(str(file_path), start, end)

    assert len(df) == 2

    val = df.iloc[0]["Сумма операции"]

    assert val == -160.89

    assert isinstance(val, (float, np.floating))
