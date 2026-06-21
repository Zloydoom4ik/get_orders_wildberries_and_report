import os

from dotenv import load_dotenv


load_dotenv()

WB_API_TOKEN = os.getenv("WB_API_TOKEN")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

WB_ORDERS_URL = "https://statistics-api.wildberries.ru/api/v1/supplier/orders"
TELEGRAM_API_BASE = "https://api.telegram.org"

CSV_FILENAME = "orders.csv"
TOP_N = 3  # сколько артикулов показывать в топе


def validate() -> None:
    """
    Проверяет, что все нужные переменные окружения заданы.
    """
    required = {
        "WB_API_TOKEN": WB_API_TOKEN,
        "TELEGRAM_BOT_TOKEN": TELEGRAM_BOT_TOKEN,
        "TELEGRAM_CHAT_ID": TELEGRAM_CHAT_ID,
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        raise RuntimeError(
            "Не заданы переменные окружения: "
            + ", ".join(missing)
            + ". Проверь файл .env"
        )
