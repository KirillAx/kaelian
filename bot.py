# tg @skladmaterialov
# version 1
import telebot
import json
import os
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

with open("config.json") as f:
    config = json.load(f)

bot = telebot.TeleBot(config["bot_token"])

def search_user(user_id):
    results = []
    folder = "funstat"

    for file_name in os.listdir(folder):
        if file_name.endswith(".json"):
            with open(os.path.join(folder, file_name), "r") as file:
                try:
                    data = json.load(file)
                    for user in data.get("users", []):
                        if user["user_id"] == user_id:
                            results.append(user)
                except json.JSONDecodeError:
                    continue
    return results

def format_user_data(user_data, page, total_pages):
    return (
        f"Запись {page + 1} из {total_pages}:\n"
        f"- Имя: {user_data.get('first_name', 'Неизвестно')} {user_data.get('last_name', 'Неизвестно')}\n"
        f"- Юзернейм: @{user_data.get('username', 'Неизвестно')}\n"
        f"- Телефон: {user_data.get('phone', 'Неизвестно')}\n"
        f"- Дата сообщения: {user_data.get('message_date', 'Неизвестно')}\n"
        f"- Содержание сообщения: {user_data.get('message_content', 'Нет текста')}\n"
        f"- Ссылка на сообщение: {user_data.get('message_link', 'Нет ссылки')}\n"
        f"- Чат: {user_data.get('chat_name', 'Неизвестно')} (ID: {user_data.get('chat_id', 'Неизвестно')})\n"
        f"- Количество медиа: {user_data.get('media_count', 0)}\n"
        "-----------------------------"
    )

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Добро пожаловать! Введите ID пользователя для поиска информации.\nТелеграм @end_days")

@bot.message_handler(func=lambda message: message.text.isdigit())
def handle_user_id(message):
    user_id = int(message.text)
    results = search_user(user_id)

    if results:
        page = 0
        total_pages = len(results)
        user_data = format_user_data(results[page], page, total_pages)
        markup = get_navigation_markup(page, total_pages, user_id)
        bot.send_message(message.chat.id, user_data, reply_markup=markup)
    else:
        bot.reply_to(message, "Пользователь не найден.")

@bot.callback_query_handler(func=lambda call: call.data.startswith("page_"))
def handle_pagination(call):
    data = call.data.split("_")
    page = int(data[1])
    user_id = int(data[2])
    results = search_user(user_id)

    if results:
        total_pages = len(results)
        user_data = format_user_data(results[page], page, total_pages)
        markup = get_navigation_markup(page, total_pages, user_id)
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=user_data,
            reply_markup=markup
        )

def get_navigation_markup(current_page, total_pages, user_id):
    markup = InlineKeyboardMarkup()
    buttons = []

    if current_page > 0:
        buttons.append(InlineKeyboardButton("◀️", callback_data=f"page_{current_page - 1}_{user_id}"))
    if current_page < total_pages - 1:
        buttons.append(InlineKeyboardButton("▶️", callback_data=f"page_{current_page + 1}_{user_id}"))

    markup.row(*buttons)
    return markup

bot.polling()