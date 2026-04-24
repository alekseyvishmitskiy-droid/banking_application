import json
from typing import Any, Dict, List

import pytest

from src.services_finding_individuals import search_personal_transfers


def test_search_personal_transfers_success() -> None:
    """Проверка фильтрации корректных данных."""
    mock_data: List[Dict[str, Any]] = [
        {"Категория": "Переводы", "Описание": "Константин Л.", "Сумма": -800.0},
        {"Категория": "Супермаркеты", "Описание": "Колхоз", "Сумма": -160.89},
        {"Категория": "Переводы", "Описание": "Оплата ЖКХ", "Сумма": -500.0},
    ]

    result_json = search_personal_transfers(mock_data)
    result_list = json.loads(result_json)

    assert len(result_list) == 1
    assert result_list[0]["Описание"] == "Константин Л."
    assert result_list[0]["Категория"] == "Переводы"


def test_search_personal_transfers_empty() -> None:
    """Проверка работы с пустым списком."""
    assert search_personal_transfers([]) == "[]"


@pytest.mark.parametrize("description", ["Валерий А.", "Сергей З.", "Артем П."])
def test_search_personal_transfers_regex(description: str) -> None:
    """Проверка срабатывания регулярного выражения на разные имена."""
    data = [{"Категория": "Переводы", "Описание": description}]
    result = json.loads(search_personal_transfers(data))
    assert len(result) == 1
