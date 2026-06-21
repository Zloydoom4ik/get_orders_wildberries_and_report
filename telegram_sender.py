"""
Считаем топ артикулов по количеству заказов и шлём в Telegram.
"""
from collections import Counter

import requests

import config


def build_top_message(rows: list[dict], top_n: int = config.TOP_N) -> str:
    """
    Считает топ-N артикулов по числу заказов и собирает текст сообщения.

    Counter сам подсчитывает повторения артикулов,
    most_common(n) возвращает n самых частых.
    """
    if not rows:
        return "За вчера заказов нет."

    counter = Counter(row["article"] for row in rows)
    top = counter.most_common(top_n)

    lines = [f"Топ-{top_n} артикулов по количеству заказов за вчера:", ""]
    for i, (article, count) in enumerate(top):
        lines.append(f"{i + 1}. {article} — {count} шт.")

    lines.append("")
    lines.append(f"Всего заказов за день: {len(rows)}")
    return "\n".join(lines)


def send_message(text: str) -> None:
    """Отправляет текст в Telegram через Bot API."""
    base = f"{config.TELEGRAM_API_BASE}/bot{config.TELEGRAM_BOT_TOKEN}"
    url = f"{base}/sendMessage"
    payload = {"chat_id": config.TELEGRAM_CHAT_ID, "text": text}

    response = requests.post(url, data=payload, timeout=30)
    response.raise_for_status()
    print("Сообщение отправлено в Telegram")
