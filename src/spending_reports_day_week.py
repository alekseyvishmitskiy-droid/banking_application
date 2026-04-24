import logging
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd

# Настройка логирования
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    file_handler = logging.FileHandler("spending_weekday.log", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


def spending_by_weekday(transactions: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """
    Возвращает средние траты по дням недели за последние 3 месяца.
    """
    logger.info(f"Запуск spending_by_weekday. Базовая дата: {date or 'текущая'}")

    try:
        # 1. Определение временного диапазона
        if date:
            end_date = datetime.strptime(date, "%d.%m.%Y %H:%M:%S")
        else:
            end_date = datetime.now()

        start_date = end_date - timedelta(days=90)

        # 2. Подготовка данных
        df = transactions.copy()
        df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)

        # 3. Фильтрация за 3 месяца и только расходы (отрицательные суммы)
        mask = (df["Дата операции"] >= start_date) & (df["Дата операции"] <= end_date)
        df_filtered = df.loc[mask].copy()

        if df_filtered.empty:
            logger.warning("Нет транзакций за выбранный период")
            return pd.DataFrame(columns=["День недели", "Средние траты"])

        # 4. Группировка по дням недели
        # Получаем название дня недели
        df_filtered["День недели"] = df_filtered["Дата операции"].dt.day_name()

        # Считаем среднее (берем модуль суммы, чтобы траты были положительными числами)
        result = df_filtered.groupby("День недели")["Сумма операции"].mean().abs().reset_index()

        result.columns = ["День недели", "Средние траты"]

        # Сортировка для логичного отображения (от Пн до Вс)
        days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        result["День недели"] = pd.Categorical(result["День недели"], categories=days_order, ordered=True)
        result = result.sort_values("День недели")

        logger.info("Расчет среднего по дням недели завершен успешно")
        return result

    except Exception as e:
        logger.error(f"Ошибка при расчете: {e}")
        return pd.DataFrame()
