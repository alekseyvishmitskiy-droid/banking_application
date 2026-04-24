import json
import logging
import re
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


def search_phone_transactions(transactions: List[Dict[str, Any]]) -> str:
    """
    Ищет транзакции, в описании которых есть мобильные номера.
    Возвращает JSON-строку.
    """
    # Регулярное выражение для поиска номеров:
    # +7 или 8, затем 9xx, затем цифры с возможными пробелами и дефисами
    phone_pattern = re.compile(r"(?:\+7|8)[\s-]?\(?9\d{2}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}")

    results = []

    logger.info("Начало поиска транзакций с номерами телефонов.")

    for trans in transactions:
        description = str(trans.get("description", ""))
        if phone_pattern.search(description):
            results.append(trans)

    logger.info(f"Найдено транзакций: {len(results)}")

    # ensure_ascii=False важен для корректного отображения кириллицы
    return json.dumps(results, ensure_ascii=False, indent=4)
