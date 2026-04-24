import logging
import math
from datetime import datetime
from typing import Any, Dict, List

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def investment_bank(month: str, transactions: List[Dict[str, Any]], limit: int) -> float:
    """
    Рассчитывает сумму для Инвесткопилки на основе округления трат.
    """
    total_investment: float = 0.0

    for row in transactions:
        if row.get("Статус") != "OK":
            continue

        category = str(row.get("Категория", ""))
        if category in ["Переводы", "Пополнения"]:
            continue

        date_str = str(row.get("Дата операции", ""))
        try:
            date_obj = datetime.strptime(date_str, "%d.%m.%Y %H:%M:%S")
            if date_obj.strftime("%Y-%m") != month:
                continue
        except ValueError:
            logger.error(f"Ошибка формата даты: {date_str}")
            continue

        raw_amount = row.get("Сумма операции", 0.0)
        try:
            amount = abs(float(str(raw_amount).replace(",", ".")))
            if amount <= 0:
                continue
        except ValueError:
            logger.error(f"Ошибка формата суммы: {raw_amount}")
            continue

        rounded_amount = math.ceil(amount / limit) * limit
        investment = rounded_amount - amount

        total_investment += investment

        logger.info(f"Трата {amount} округлена до {rounded_amount}. Копилка: +{investment:.2f}")

    return round(total_investment, 2)
