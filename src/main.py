import json
import logging
from datetime import datetime

from src.cashbank_service import analyze_cashback_categories
from src.events_page import get_events_page_json
from src.investment_service import investment_bank
from src.main_page import get_main_page_json
from src.phone_search_services import search_phone_transactions
from src.services_finding_individuals import search_personal_transfers
from src.simple_search_services import search_transactions
from src.spending_reports_category import spending_by_category
from src.spending_reports_day_week import spending_by_weekday
from src.spending_working_weekend_expenses import spending_by_workday
from src.views import load_and_filter_data

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def run_all_services(target_date_str: str, excel_file: str) -> None:
    """Функция запускает все аналитические модули проекта."""

    logger.info(f"--- ЗАПУСК ПОЛНОГО АНАЛИЗА ДЛЯ {target_date_str} ---")

    dt = datetime.strptime(target_date_str, "%Y-%m-%d %H:%M:%S")
    start_of_month = dt.replace(day=1, hour=0, minute=0, second=0)

    df = load_and_filter_data(excel_file, start_of_month, dt)
    transactions_list = json.loads(df.to_json(orient="records", date_format="iso"))
    # БЛОК 1: СТРАНИЦЫ ИНТЕРФЕЙСА
    print("\n[1] Генерация страниц JSON:")
    print("Главная страница:", get_main_page_json(target_date_str, excel_file))
    print("Страница событий:", get_events_page_json(target_date_str, range_type="M", excel_path=excel_file))

    # БЛОК 2: БАНКОВСКИЕ СЕРВИСЫ
    print("\n[2] Банковские расчеты:")
    cb_res = analyze_cashback_categories(transactions_list, dt.year, dt.month)
    print(f"Анализ кешбэка (5%): {cb_res}")

    inv_res = investment_bank(dt.strftime("%Y-%m"), transactions_list, limit=50)
    print(f"Инвесткопилка (округление 50): {inv_res} руб.")

    # БЛОК 3: ПОИСКОВЫЕ СЕРВИСЫ
    print("\n[3] Поиск данных:")
    print("Поиск номеров телефонов:", search_phone_transactions(transactions_list))
    print("Поиск переводов физлицам:", search_personal_transfers(transactions_list))

    simple_search = search_transactions("Супермаркет", json.dumps({"transactions": transactions_list}))
    print("Простой поиск (Супермаркет):", simple_search)

    # БЛОК 4: ОТЧЕТЫ ПО РАСХОДАМ
    print("\n[4] Аналитические отчеты:")

    cat_report = spending_by_category(df, "Супермаркеты", target_date_str)
    print(f"Траты в категории 'Супермаркеты' за 90 дней: {len(cat_report)} операций.")

    # Траты по дням недели
    weekday_report = spending_by_weekday(df, target_date_str)
    print("Средние траты по дням недели:")
    print(weekday_report)

    workday_report = spending_by_workday(df, target_date_str)
    print("Средние траты Будни vs Выходные:")
    print(workday_report)


if __name__ == "__main__":
    import os

    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)

    EXCEL_PATH = os.path.join(project_root, "data", "operations.xlsx")
    DATE_TO_ANALYZE = "2021-12-31 16:44:00"

    if not os.path.exists(EXCEL_PATH):
        print(f"❌ Файл не найден по пути: {EXCEL_PATH}")
        print("Пожалуйста, создайте папку 'data' и положите туда 'operations.xls'")
    else:
        run_all_services(DATE_TO_ANALYZE, EXCEL_PATH)
