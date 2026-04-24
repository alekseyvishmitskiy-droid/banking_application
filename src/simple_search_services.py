import json
import logging
from typing import Any, Dict, List

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def search_transactions(query: str, data_json: str) -> str:
    """Поиск строки в описании или категории транзакций."""
    try:
        data: Dict[str, Any] = json.loads(data_json)
        transactions: List[Dict[str, Any]] = data.get("transactions", [])

        logger.info(f"Выполняется поиск по запросу: '{query}'")

        query_lower = query.lower()

        results: List[Dict[str, Any]] = [
            t
            for t in transactions
            if query_lower in str(t.get("description", "")).lower()
            or query_lower in str(t.get("category", "")).lower()
        ]

        logger.info(f"Найдено совпадений: {len(results)}")
        return json.dumps({"results": results}, ensure_ascii=False, indent=4)

    except json.JSONDecodeError:
        logger.error("Ошибка: Некорректный формат JSON")
        return json.dumps({"error": "Invalid JSON"}, indent=4)
