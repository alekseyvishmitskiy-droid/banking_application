import json

from src.simple_search_services import search_transactions

mock_db: str = """
{
    "transactions": [
        {"id": 1, "description": "Купил кофе", "category": "Еда", "amount": 250},
        {"id": 2, "description": "Подписка Netflix", "category": "Развлечения", "amount": 900},
        {"id": 3, "description": "Обед в кафе", "category": "Еда", "amount": 1200}
    ]
}
"""


def test_search_by_description() -> None:
    """Проверка поиска по описанию (возврат объекта)."""
    response_json = search_transactions("кофе", mock_db)
    data = json.loads(response_json)

    assert len(data["results"]) == 1
    assert data["results"][0]["description"] == "Купил кофе"


def test_search_by_category() -> None:
    """Проверка поиска по категории."""
    response_json = search_transactions("Развлечения", mock_db)
    data = json.loads(response_json)

    assert any(t["category"] == "Развлечения" for t in data["results"])


def test_search_case_insensitive() -> None:
    """Проверка работы с разными регистрами."""
    response_json = search_transactions("ЕДА", mock_db)
    data = json.loads(response_json)

    descriptions = [t["description"] for t in data["results"]]
    assert "Купил кофе" in descriptions
    assert "Обед в кафе" in descriptions


def test_empty_search() -> None:
    """Проверка пустого результата."""
    response_json = search_transactions("Космос", mock_db)
    data = json.loads(response_json)
    assert data["results"] == []
