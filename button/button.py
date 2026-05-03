import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# 1. Sozlamalar
API_TOKEN = '8477341448:AAFFLkljdcq2RNI6NC8z9ySBzPPvQuOyth4'
logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# 2. Asosiy Menyular (Reply Keyboard)
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🍴 Menyu")],
        [KeyboardButton(text="🛒 Savatcha"), KeyboardButton(text="📦 Buyurtmalarim")],
        [KeyboardButton(text="✍️ Fikr bildirish"), KeyboardButton(text="⚙️ Sozlamalar")]
    ],
    resize_keyboard=True
)

category_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🌯 Lavash"), KeyboardButton(text="🍔 Burger")],
        [KeyboardButton(text="🥤 Ichimliklar"), KeyboardButton(text="🍟 Gazaklar")],
        [KeyboardButton(text="⬅️ Orqaga")]
    ],
    resize_keyboard=True
)

# 3. Savatchaga qo'shish tugmasi (Funksiya)
def get_product_keyboard():
    buttons = [
        [
            InlineKeyboardButton(text="➖", callback_data="minus"),
            InlineKeyboardButton(text="1", callback_data="count"),
            InlineKeyboardButton(text="➕", callback_data="plus")
        ],
        [InlineKeyboardButton(text="🛒 Savatchaga qo'shish", callback_data="add_to_cart")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# 4. Handlerlar

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("EVOS botiga xush kelibsiz!", reply_markup=main_menu)

@dp.message(F.text == "🍴 Menyu")
@dp.message(F.text == "⬅️ Orqaga")
async def show_menu(message: types.Message):
    await message.answer("Kategoriyani tanlang:", reply_markup=category_menu)

# --- BO'LIMLAR ---

# LAVASH
@dp.message(F.text == "🌯 Lavash")
async def show_lavash(message: types.Message):
    await message.answer_photo(
        photo="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTJqFUBf27izhjd4xOFl49PsjpIeMh09mTsng&s",
        caption="🌯 **Lavash Standart**\n\nNarxi: 28,000 so'm\n\nTarkibi: Go'sht, chips, pomidor, bodring, maxsus sous.",
        reply_markup=get_product_keyboard(),
        parse_mode="Markdown"
    )

# BURGER
@dp.message(F.text == "🍔 Burger")
async def show_burger(message: types.Message):
    await message.answer_photo(
        photo="https://media.istockphoto.com/id/2061716709/ru/%D1%84%D0%BE%D1%82%D0%BE/%D0%B1%D1%83%D1%80%D0%B3%D0%B5%D1%80-%D1%81-%D1%80%D0%B5%D0%B1%D1%80%D1%8B%D1%88%D0%BA%D0%B0%D0%BC%D0%B8-%D0%BD%D0%B0-%D0%B3%D1%80%D0%B8%D0%BB%D0%B5.jpg?s=612x612&w=0&k=20&c=yEaDAG2U77bKbdunXd66z-dONz3Yz3KXooCpuUiUeIc=",
        caption="🍔 **Gamburger**\n\nNarxi: 22,000 so'm\n\nTarkibi: Yumshoq bulochka, kotlet, marul, pomidor, maxsus sous.",
        reply_markup=get_product_keyboard(),
        parse_mode="Markdown"
    )

# ICHIMLIKLAR
@dp.message(F.text == "🥤 Ichimliklar")
async def show_drinks(message: types.Message):
    await message.answer_photo(
        photo="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRAqv2_-xIYN9XzeatUHATWenSzPQjggebjhg&s",
        caption="🥤 **Coca-Cola 0.5L**\n\nNarxi: 10,000 so'm\n\nSalqinlantiruvchi ichimlik.",
        reply_markup=get_product_keyboard(),
        parse_mode="Markdown"
    )

# GAZAKLAR (FRI)
@dp.message(F.text == "🍟 Gazaklar")
async def show_snacks(message: types.Message):
    await message.answer_photo(
        photo="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRoVFuxE3w4OWAurjPP38KLwkLdUU7cvPyhTw&s",
        caption="🍟 **Kartofel Fri**\n\nNarxi: 14,000 so'm\n\nQarsildoq oltinrang kartoshka fri.",
        reply_markup=get_product_keyboard(),
        parse_mode="Markdown"
    )

# 5. Botni ishga tushirish
async def main():
    print("Bot ishlamoqda... (Pop!_OS)")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to'xtatildi")