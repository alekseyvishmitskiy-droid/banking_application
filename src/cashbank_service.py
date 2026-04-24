import json
from datetime import datetime
from typing import Any, Dict, List, Union

TransactionData = Dict[str, Any]


def analyze_cashback_categories(data: List[TransactionData], year: int, month: int) -> str:
    """
    Анализирует категории для выбора повышенного кешбэка (5%).
    Учитывает правила округления: за каждые полные 100 рублей.
    """
    category_cashback: Dict[str, float] = {}

    for row in data:
        status: str = str(row.get("Статус", ""))
        category: str = str(row.get("Категория", "Прочее"))

        if status != "OK" or category in ["Переводы", "Пополнения", "Наличные"]:
            continue

        date_str: str = str(row.get("Дата операции", ""))
        try:
            date_obj: datetime = datetime.strptime(date_str, "%d.%m.%Y %H:%M:%S")
        except ValueError:
            continue

        if date_obj.year == year and date_obj.month == month:
            raw_amount: Union[str, float, int] = row.get("Сумма операции", 0)
            clean_amount: float = abs(float(str(raw_amount).replace(",", ".")))

            potential_cb: int = int(clean_amount // 100) * 5

            if potential_cb > 0:
                category_cashback[category] = category_cashback.get(category, 0.0) + potential_cb

    final_result: Dict[str, int] = {k: int(v) for k, v in category_cashback.items()}

    sorted_result: Dict[str, int] = dict(sorted(final_result.items(), key=lambda item: item[1], reverse=True))

    return json.dumps(sorted_result, ensure_ascii=False, indent=4)
