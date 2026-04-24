import json
import logging
from datetime import datetime
from typing import Any, Dict, List

import pandas as pd
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

load_dotenv()


def get_greeting(dt: datetime) -> str:
    """Возвращает приветствие в зависимости от времени суток."""
    hour = dt.hour
    if 6 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def get_currency_rates(currencies: List[str]) -> List[Dict[str, Any]]:
    """Получает курсы валют (заглушка/пример интеграции с API)."""
    mock_rates = {"USD": 73.21, "EUR": 87.08}
    return [{"currency": c, "rate": mock_rates.get(c, 0.0)} for c in currencies]


def get_stock_prices(stocks: List[str]) -> List[Dict[str, Any]]:
    """Получает цены акций (заглушка/пример интеграции с TwelveData/yfinance)."""
    mock_stocks = {"AAPL": 150.12, "AMZN": 3173.18, "GOOGL": 2742.39, "MSFT": 296.71, "TSLA": 1007.08}
    return [{"stock": s, "price": mock_stocks.get(s, 0.0)} for s in stocks]


def get_main_page_json(date_time_str: str, excel_path: str = "data/operations.xls") -> str:
    """Основная функция для формирования JSON главной страницы."""
    try:
        dt = datetime.strptime(date_time_str, "%Y-%m-%d %H:%M:%S")
        start_of_month = dt.replace(day=1, hour=0, minute=0, second=0)

        df = pd.read_excel(excel_path)
        df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)

        month_data = df[(df["Дата операции"] >= start_of_month) & (df["Дата операции"] <= dt)]

        cards_list = []
        card_groups = month_data.dropna(subset=["Номер карты"]).groupby("Номер карты")

        for card_name, group in card_groups:
            spent = abs(group[group["Сумма операции"] < 0]["Сумма операции"].sum())
            cards_list.append(
                {
                    "last_digits": str(card_name).replace("*", "")[-4:],
                    "total_spent": round(float(spent), 2),
                    "cashback": round(float(spent / 100), 2),
                }
            )

        top_5_df = month_data.reindex(month_data["Сумма операции"].abs().sort_values(ascending=False).index).head(5)

        top_transactions = [
            {
                "date": row["Дата операции"].strftime("%d.%m.%Y"),
                "amount": round(float(row["Сумма операции"]), 2),
                "category": str(row["Категория"]),
                "description": str(row["Описание"]),
            }
            for _, row in top_5_df.iterrows()
        ]

        response = {
            "greeting": get_greeting(dt),
            "cards": cards_list,
            "top_transactions": top_transactions,
            "currency_rates": get_currency_rates(["USD", "EUR"]),
            "stock_prices": get_stock_prices(["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]),
        }

        return json.dumps(response, ensure_ascii=False, indent=2)

    except Exception as e:
        logger.error(f"Ошибка при формировании главной страницы: {e}")
        return json.dumps({"error": str(e)}, ensure_ascii=False)


if __name__ == "__main__":
    print(get_main_page_json("2021-12-21 15:00:00"))
