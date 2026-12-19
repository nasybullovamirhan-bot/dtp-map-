import os
import time
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
from supabase import create_client, Client

# ===== НАСТРОЙКИ =====
TOKEN = "9264110900:AAHjLJJcwZJ7zmKRoVLbdReXhNGl1arkBMc"
SUPABASE_URL = "https://wvpknhtnrerhvxnstfow.supabase.co/rest/v1/"       # https://xxxx.supabase.co
SUPABASE_KEY = "sb_publishable_iOjRiczOlFoS8OB_svlANA_NZQ7Y0mh"          # eyJhbGciOiJIUzI1NiIs...
# =====================

sb: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
dp = Dispatcher()

# Клавиатура с кнопкой геолокации и кнопкой карты
geo_keyboard = ReplyKeyboardMarkup(
       keyboard=[
           [KeyboardButton(text="📍 Отправить геолокацию", request_location=True)],
           [KeyboardButton(text="🗺 Открыть карту ДТП", web_app=WebAppInfo(url="https://nasybullovamirhan-bot.github.io/dtp-map/"))]
       ],
       resize_keyboard=True
   )

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я бот для фиксации ДТП.\n\n"
        "📍 Нажми кнопку, чтобы отправить геолокацию и описание.\n"
        "🗺 Нажми «Открыть карту ДТП», чтобы посмотреть все аварии на карте.",
        reply_markup=geo_keyboard
    )

@dp.message(F.location)
async def handle_location(message: types.Message):
    lat = message.location.latitude
    lon = message.location.longitude
    await message.answer(
        "Геолокация принята! Теперь напиши короткое описание ДТП "
        "(например: 'две машины, перекрыта правая полоса')."
    )
    # Сохраняем черновик в сессию бота (упрощённо — через атрибут пользователя)
    message.from_user._draft = {"lat": lat, "lon": lon}

@dp.message(F.text)
async def handle_text(message: types.Message):
    description = message.text
    draft = getattr(message.from_user, "_draft", None)
    if not draft:
        await message.answer("Сначала отправь геолокацию кнопкой 📍.")
        return
    
    # Записываем в Supabase
    try:
        sb.table("accidents").insert({
            "lat": draft["lat"],
            "lon": draft["lon"],
            "description": description
        }).execute()
        await message.answer("✅ Спасибо! ДТП добавлено на карту.", reply_markup=geo_keyboard)
    except Exception as e:
        await message.answer(f"Ошибка при сохранении: {e}")
    finally:
        message.from_user._draft = None

async def main():
    bot = Bot(token=TOKEN)
    print("Бот запущен. Жду сообщений в Telegram...")
    await dp.start_polling(bot)

import asyncio
asyncio.run(main())