"""
Точка входа. Получение заказов, нормализация, сохранение в CSV и отправка
в телеграм.
"""
import wb_orders
import telegram_sender


def main() -> None:
    # Выгрузка из WB и запись в CSV. Возвращает строки для отправки сообщения
    rows = wb_orders.run()

    # Отправка сообщения в телеграм
    message = telegram_sender.build_top_message(rows)

    print("---- сообщение в Telegram ----")
    print(message)
    print("------------------------------")

    telegram_sender.send_message(message)


if __name__ == "__main__":
    main()
