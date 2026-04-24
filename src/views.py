import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()


def get_user_settings() -> Dict[str, List[str]]:
    """Загрузка настроек пользователя."""
    with open("user_settings.json", "r", encoding="utf-8") as f:
        data: Dict[str, List[str]] = json.load(f)
        return data


def get_currency_rates(currencies: List[str]) -> List[Dict[str, Any]]:
    url = "https://exchangerate-api.com"
    try:
        response = requests.get(url, timeout=5)
        rates: Dict[str, float] = response.json().get("rates", {})
        return [{"currency": c, "rate": round(1 / rates[c], 2)} for c in currencies if c in rates]
    except Exception:
        return []


def get_stock_prices(stocks: List[str]) -> List[Dict[str, Any]]:
    """Цены акций через API."""
    api_key: Optional[str] = os.getenv("STOCK_API_KEY")
    if not api_key:
        return []

    result: List[Dict[str, Any]] = []
    for s in stocks:
        url = f"https://twelvedata.com{s}&apikey={api_key}"
        try:
            res = requests.get(url, timeout=5).json()
            if "price" in res:
                result.append({"stock": s, "price": round(float(res["price"]), 2)})
        except requests.RequestException, ValueError, KeyError:
            continue
    return result


def load_and_filter_data(excel_path: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
    """Чтение и фильтрация Excel с гарантированным преобразованием сумм."""
    df: pd.DataFrame = pd.read_excel(excel_path)

    df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)

    df["Сумма операции"] = df["Сумма операции"].astype(str).str.replace(",", ".").str.strip()

    df["Сумма операции"] = pd.to_numeric(df["Сумма операции"], errors="coerce")

    mask = (df["Дата операции"] >= start_date) & (df["Дата операции"] <= end_date)
    return df.loc[mask].copy()
