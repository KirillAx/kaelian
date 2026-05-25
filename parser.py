# tg @skladmaterialov
# version 1
from telethon import TelegramClient
from telethon.tl.types import User
import json
import os
from datetime import datetime
import asyncio

with open("config.json") as f:
    config = json.load(f)

client = TelegramClient('parser_session', config['api_id'], config['api_hash'])

def is_duplicate(user_id, message_link, file_path):
    if not os.path.exists(file_path):
        return False
    with open(file_path, "r") as file:
        try:
            data = json.load(file)
            for user in data.get("users", []):
                if user["user_id"] == user_id and user["message_link"] == message_link:
                    return True
        except json.JSONDecodeError:
            print(f"[Ошибка]: Не удалось прочитать файл {file_path}")
            return False
    return False

async def parse_chat(dialog, current_file):
    async for message in client.iter_messages(dialog.id):
        user = message.sender
        if isinstance(user, User) and not user.bot:
            message_link = f"https://t.me/{dialog.entity.username}/{message.id}"
            if is_duplicate(user.id, message_link, current_file):
                print(f"[INFO]: Дубликат найден для пользователя {user.id}, пропускаем.")
                continue

            user_data = {
                "user_id": user.id,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "username": user.username,
                "phone": user.phone,
                "message_date": message.date.isoformat(),
                "message_link": message_link,
                "message_content": message.text,
                "media_count": 1 if message.media else 0,
                "chat_name": dialog.name,
                "chat_id": dialog.id
            }

            with open(current_file, "r+") as f:
                data = json.load(f)
                data["users"].append(user_data)
                f.seek(0)
                json.dump(data, f, indent=4)
                f.truncate()

            print(f"[INFO]: Данные пользователя {user.id} сохранены.")

            if os.path.getsize(current_file) > 50 * 1024 * 1024:
                current_file = f"funstat/data_{datetime.now().strftime('%Y%m%d%H%M%S')}.json"
                with open(current_file, "w") as f:
                    json.dump({"users": []}, f, indent=4)
                print(f"[INFO]: Создан новый файл {current_file}")

            await asyncio.sleep(0.5)

async def parse_chats():
    async with client:
        dialogs = await client.get_dialogs()
        folder = "funstat"
        os.makedirs(folder, exist_ok=True)

        current_file = f"{folder}/data_{datetime.now().strftime('%Y%m%d%H%M%S')}.json"
        with open(current_file, "w") as f:
            json.dump({"users": []}, f, indent=4)

        print("[INFO]: Начало парсинга чатов...")

        tasks = []
        for dialog in dialogs:
            if dialog.is_group or dialog.is_channel:
                if hasattr(dialog.entity, 'username') and dialog.entity.username:
                    participants_count = dialog.entity.participants_count
                    if participants_count and 500 <= participants_count <= 10000:
                        print(f"[INFO]: Парсинг чата '{dialog.name}' с {participants_count} участниками.")
                        tasks.append(parse_chat(dialog, current_file))

        await asyncio.gather(*tasks)

async def run_parser():
    while True:
        await parse_chats()
        print("[INFO]: Парсинг завершен. Перерыв на 10 минут.")
        await asyncio.sleep(10 * 60)

asyncio.run(run_parser())