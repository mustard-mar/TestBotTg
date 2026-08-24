import os
from dotenv import load_dotenv
load_dotenv()

import asyncio
import logging
from aiogram import Bot
from streamlink import Streamlink, StreamlinkError

# Настройки
TG_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT")
TWITCH_CHANNEL = os.getenv("CHANNEL")  # Имя каналы на Twitch
CHECK_INTERVAL = 60  # Интервал проверки в секундах

bot = Bot(token=TG_TOKEN)
session = Streamlink()

def check_twitch_live(channel: str) -> bool:
    """Проверка наличия активного стрима без использования Twitch API."""
    try:
        streams = session.streams(f"https://www.twitch.tv/{channel}")
        return len(streams) > 0
    except StreamlinkError:
        return False

async def main():
    is_live = False

    while True:
        try:
            # Выполняем синхронный запрос streamlink в отдельном потоке
            currently_live = await asyncio.to_thread(check_twitch_live, TWITCH_CHANNEL)

            if currently_live and not is_live:
                is_live = True
                message = (
                    f"🔴 **{TWITCH_CHANNEL}** запустил трансляцию!\n\n"
                    f"https://twitch.tv/{TWITCH_CHANNEL}"
                )
                print(message)
                await bot.send_message(CHAT_ID, message, parse_mode="Markdown")
            elif not currently_live:
                is_live = False

        except Exception as e:
            logging.error(f"Ошибка проверки: {e}")

        await asyncio.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())