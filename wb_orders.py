"""
Выгрузка заказов за вчерашний день из Wildberries Statistics API
и сохранение нужных полей в CSV.
"""
import csv
from datetime import datetime, timedelta, timezone

import requests

import config

# WB отдаёт даты в московском времени (UTC+3),
# поэтому "вчера" тоже считаем по МСК, а не по локали машины.
MSK = timezone(timedelta(hours=3))

CSV_HEADERS = ["order_date", "article", "product_name", "status", "price"]


def get_yesterday() -> str:
    """Вчерашняя дата по МСК в формате YYYY-MM-DD"""
    yesterday = datetime.now(MSK).date() - timedelta(days=1)
    return yesterday.strftime("%Y-%m-%d")


def fetch_orders(date_from: str) -> list[dict]:
    """
    Забирает заказы за конкретную дату.

    flag=1 -> вернутся все заказы с датой (датой заказа, не изменения),
    равной date_from (время в дате игнорируется).
    Токен передаётся в заголовке Authorization.
    """
    headers = {"Authorization": config.WB_API_TOKEN}
    params = {"dateFrom": date_from, "flag": 1}

    response = requests.get(
        config.WB_ORDERS_URL,
        headers=headers,
        params=params,
        timeout=60,
    )
    # Если WB ответит ошибкой (401 — токен, 429 — лимит, 5xx — их сервер),
    # упадём здесь с понятным исключением, а не молча.
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        print(f"Wildberries API вернул ошибку: {e}")
    return response.json()


def transform(orders: list[dict]) -> list[dict]:
    """
    Достаёт из сырого ответа WB только нужные поля и приводит к формату CSV.

    - product_name: в /orders нет названия товара, есть только 'subject'
    - status: статуса строкой тоже нет. Есть флаг isCancel — по нему
      выводим "Отменён" / "Активен".
    - price: берём priceWithDisc (сумма с учётом скидки продавца),
      точку меняем на запятую.
    """
    rows = []
    for o in orders:
        # date в формате дд-мм-гггг
        raw_date = o.get("date", "")
        order_date = ""
        if raw_date:
            order_date = datetime.fromisoformat(raw_date).strftime("%d-%m-%Y")

        # price пишем через запятую, взял priceWithDisc, не учитываем скидку WB
        price = str(o.get("priceWithDisc", 0)).replace(".", ",")

        rows.append(
            {
                "order_date": order_date,
                "article": o.get("supplierArticle", ""),
                "product_name": o.get("subject", ""),
                "status": "Отменён" if o.get("isCancel") else "Активен",
                "price": price,
            }
        )
    return rows


def save_csv(rows: list[dict], filename: str) -> None:
    """
    Пишет строки в CSV.

    encoding="utf-8-sig" — добавляем BOM (3 байта) в начало для корректного
    отображения кириллицы.
    """
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


def run() -> list[dict]:
    """
    Дата -> запрос -> трансформация -> CSV.
    Возвращает строки, чтобы их использовать для отправки в телеграм.
    """
    config.validate()
    date_from = get_yesterday()
    print(f"Запрашиваю заказы за {date_from}...")

    raw = fetch_orders(date_from)
    print(f"Получено заказов: {len(raw)}")

    rows = transform(raw)
    save_csv(rows, config.CSV_FILENAME)
    print(f"Сохранено в {config.CSV_FILENAME}")
    return rows


if __name__ == "__main__":
    run()
