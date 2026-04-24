import json
import logging
import re
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


def search_personal_transfers(transactions: List[Dict[str, Any]]) -> str:
    """
    Фильтрует транзакции по категории 'Переводы' и наличию имени физлица в описании.
    Возвращает JSON-строку.
    """
    name_pattern = re.compile(r"[А-Я][а-я]+\s[А-Я]\.")

    results = []

    logger.info("Начало поиска переводов физическим лицам.")

    for trans in transactions:
        category = str(trans.get("Категория", ""))
        description = str(trans.get("Описание", ""))

        if category == "Переводы" and name_pattern.search(description):
            results.append(trans)

    logger.info(f"Найдено подходящих переводов: {len(results)}")

    return json.dumps(results, ensure_ascii=False, indent=4)
