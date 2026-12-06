import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

# ВСТАВЬ СВОИ ДАННЫЕ ПРЯМО СЮДА:
BOT_TOKEN = "9147628395:AAEggGFVTtI7CcvpE5u_Wvw3ALvzd77R5E4"
ADMIN_ID = 954432909  # Твой числовой ID из @userinfobot (без кавычек)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Это анонимный ящик для стрима.\n\n"
        "Напиши сюда вопрос, историю или тему для болталки — "
        "я анонимно передам это стримеру."
    )


@dp.message(F.chat.id == ADMIN_ID, F.reply_to_message)
async def reply_to_anon(message: Message):
    original = message.reply_to_message
    text = original.text or original.caption or ""

    if "[id:" not in text or "]" not in text:
        await message.answer("Ответь реплаем именно на анонимное сообщение.")
        return

    try:
        target_id = int(text.split("[id:", 1)[1].split("]", 1)[0])
        await bot.send_message(
            chat_id=target_id,
            text=f"💬 Ответ со стрима:\n\n{message.text or 'Медиа-ответ'}",
        )
        await message.answer("✅ Отправлено.")
    except Exception as e:
        await message.answer(f"Ошибка: {e}")


@dp.message(F.chat.id != ADMIN_ID)
async def handle_anon_message(message: Message):
    user_id = message.from_user.id
    header = f"🕵️ Аноним [id:{user_id}]:\n\n"

    if message.text:
        await bot.send_message(chat_id=ADMIN_ID, text=header + message.text)
    elif message.photo:
        await bot.send_photo(
            chat_id=ADMIN_ID,
            photo=message.photo[-1].file_id,
            caption=header + (message.caption or ""),
        )
    elif message.voice:
        await bot.send_voice(
            chat_id=ADMIN_ID,
            voice=message.voice.file_id,
            caption=f"🕵️ Анонимное голосовое [id:{user_id}]",
        )
    else:
        await message.answer("Пока работают только текст, фото и голосовые.")
        return

    await message.answer("Ушло стримеру!")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())