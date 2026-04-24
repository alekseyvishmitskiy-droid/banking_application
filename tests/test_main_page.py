import json
from datetime import datetime
from typing import Any, Dict
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from src.main_page import get_greeting, get_main_page_json


@pytest.mark.parametrize(
    "hour, expected",
    [
        (9, "Доброе утро"),
        (15, "Добрый день"),
        (20, "Добрый вечер"),
        (3, "Доброй ночи"),
    ],
)
def test_get_greeting(hour: int, expected: str) -> None:
    dt = datetime(2023, 1, 1, hour, 0)
    assert get_greeting(dt) == expected


@pytest.fixture
def mock_excel_data() -> pd.DataFrame:
    """Создает тестовый набор данных для имитации Excel."""
    return pd.DataFrame(
        {
            "Дата операции": ["20.12.2021 10:00:00", "21.12.2021 12:00:00", "01.01.2022 10:00:00"],
            "Номер карты": ["*1111", "*1111", "*2222"],
            "Сумма операции": [-1000.0, -2500.0, -500.0],
            "Категория": ["Супермаркеты", "Аптеки", "Транспорт"],
            "Описание": ["Магнит", "Ригла", "Такси"],
        }
    )


@patch("pandas.read_excel")
def test_get_main_page_json_success(mock_read: MagicMock, mock_excel_data: pd.DataFrame) -> None:
    """Тест успешного формирования JSON с моком данных pandas."""
    mock_read.return_value = mock_excel_data

    result_json = get_main_page_json("2021-12-21 15:00:00", excel_path="fake.xls")
    result: Dict[str, Any] = json.loads(result_json)

    assert result["greeting"] == "Добрый день"
    assert len(result["cards"]) == 1
    assert result["cards"][0]["last_digits"] == "1111"
    assert result["cards"][0]["total_spent"] == 3500.0
    assert result["cards"][0]["cashback"] == 35.0
    assert len(result["top_transactions"]) == 2
    assert result["top_transactions"][0]["amount"] == -2500.0


@patch("pandas.read_excel")
def test_get_main_page_json_empty_period(mock_read: MagicMock, mock_excel_data: pd.DataFrame) -> None:
    """Тест ситуации, когда за выбранный период нет транзакций."""
    mock_read.return_value = mock_excel_data

    result_json = get_main_page_json("2021-11-01 10:00:00", excel_path="fake.xls")
    result: Dict[str, Any] = json.loads(result_json)

    assert result["cards"] == []
    assert result["top_transactions"] == []


def test_get_main_page_json_invalid_date() -> None:
    """Тест обработки ошибки при некорректном формате даты."""
    result_json = get_main_page_json("invalid-date", excel_path="fake.xls")
    result: Dict[str, Any] = json.loads(result_json)

    assert "error" in result


@patch("pandas.read_excel")
def test_get_main_page_json_file_not_found(mock_read: MagicMock) -> None:
    """Тест обработки ошибки отсутствия файла."""
    mock_read.side_effect = FileNotFoundError("Файл не найден")

    result_json = get_main_page_json("2021-12-21 15:00:00", excel_path="missing.xls")
    result: Dict[str, Any] = json.loads(result_json)

    assert "error" in result
