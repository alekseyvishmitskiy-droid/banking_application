import json
from datetime import datetime, timedelta
from typing import Any, Dict, List

from src.views import get_currency_rates, get_stock_prices, get_user_settings, load_and_filter_data


def get_events_page_json(date_str: str, range_type: str = "M", excel_path: str = "operations.xls") -> str:
    dt: datetime = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")

    start: datetime
    if range_type == "W":
        start = (dt - timedelta(days=dt.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    elif range_type == "Y":
        start = dt.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    elif range_type == "ALL":
        start = datetime.min
    else:
        start = dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    df = load_and_filter_data(excel_path, start, dt)
    settings: Dict[str, List[str]] = get_user_settings()

    exp_df = df[df["Сумма операции"] < 0]
    transfers_mask = exp_df["Категория"].isin(["Наличные", "Переводы"])

    main_exp = exp_df[~transfers_mask].groupby("Категория")["Сумма операции"].sum().abs().sort_values(ascending=False)
    top_7: List[Dict[str, Any]] = [
        {"category": str(k), "amount": int(round(float(v)))} for k, v in main_exp.head(7).items()
    ]

    others_sum: float = float(main_exp.iloc[7:].sum())
    if others_sum > 0:
        top_7.append({"category": "Остальное", "amount": int(round(others_sum))})

    # ПОСТУПЛЕНИЯ
    inc_df = df[df["Сумма операции"] > 0]
    main_inc = inc_df.groupby("Категория")["Сумма операции"].sum().sort_values(ascending=False)
    income_list: List[Dict[str, Any]] = [
        {"category": str(k), "amount": int(round(float(v)))} for k, v in main_inc.items()
    ]

    result: Dict[str, Any] = {
        "expenses": {
            "total_amount": int(round(float(exp_df["Сумма операции"].abs().sum()))),
            "main": top_7,
            "transfers_and_cash": [
                {"category": str(k), "amount": int(round(float(v)))}
                for k, v in exp_df[transfers_mask].groupby("Категория")["Сумма операции"].sum().abs().items()
            ],
        },
        "income": {"total_amount": int(round(float(inc_df["Сумма операции"].sum()))), "main": income_list},
        "currency_rates": get_currency_rates(settings.get("user_currencies", [])),
        "stock_prices": get_stock_prices(settings.get("user_stocks", [])),
    }

    return json.dumps(result, ensure_ascii=False, indent=4)
