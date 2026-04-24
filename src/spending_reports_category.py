import logging
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd

logger: logging.Logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

file_handler: logging.FileHandler = logging.FileHandler("spending.log", encoding="utf-8")
formatter: logging.Formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


def spending_by_category(transactions: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    """
    Возвращает транзакции по категории за последние три месяца от указанной даты.
    """
    logger.info(f"Вызов функции для категории: {category}, дата: {date}")

    try:
        end_date: datetime
        if date is None:
            end_date = datetime.now()
        else:
            end_date = datetime.strptime(date, "%d.%m.%Y %H:%M:%S")

        start_date: datetime = end_date - timedelta(days=90)

        df: pd.DataFrame = transactions.copy()

        df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)

        mask = (df["Категория"] == category) & (df["Дата операции"] <= end_date) & (df["Дата операции"] >= start_date)

        result_df: pd.DataFrame = df.loc[mask]

        logger.info(f"Найдено транзакций: {len(result_df)}")
        return result_df

    except Exception as e:
        logger.error(f"Ошибка при обработке данных: {e}")
        return pd.DataFrame()
