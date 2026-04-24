import logging
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    file_handler = logging.FileHandler("spending_workday.log", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


def spending_by_workday(transactions: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """
    Возвращает средние траты в рабочие и выходные дни за последние 3 месяца.
    """
    logger.info(f"Запуск spending_by_workday. Дата отсчета: {date or 'текущая'}")

    try:
        if date:
            end_date: datetime = datetime.strptime(date, "%d.%m.%Y %H:%M:%S")
        else:
            end_date = datetime.now()

        start_date: datetime = end_date - timedelta(days=90)

        df: pd.DataFrame = transactions.copy()
        df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)

        mask = (df["Дата операции"] >= start_date) & (df["Дата операции"] <= end_date)
        df_filtered = df.loc[mask].copy()

        if df_filtered.empty:
            logger.warning("Транзакции за указанный период не найдены")
            return pd.DataFrame(columns=["Тип дня", "Средние траты"])

        df_filtered["Тип дня"] = df_filtered["Дата операции"].dt.weekday.map(
            lambda x: "Выходной" if x >= 5 else "Рабочий день"
        )

        result = df_filtered.groupby("Тип дня")["Сумма операции"].mean().abs().reset_index()

        result.columns = ["Тип дня", "Средние траты"]

        logger.info("Расчет по типам дней успешно завершен")
        return result

    except Exception as e:
        logger.error(f"Ошибка при выполнении spending_by_workday: {e}")
        return pd.DataFrame()
