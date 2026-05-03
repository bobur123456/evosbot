import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton, 
    InlineKeyboardMarkup, InlineKeyboardButton, 
    CallbackQuery
)

# 1. Sozlamalar
API_TOKEN = '8477341448:AAFFLkljdcq2RNI6NC8z9ySBzPPvQuOyth4'
logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# 🛒 Savatchani saqlash uchun vaqtincha lug'at (Xotirada saqlanadi)
user_carts = {}
user_orders = {}

# 2. Asosiy Menyular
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

# 3. Inline tugmalar funksiyasi
def get_product_keyboard(product_name, count=1):
    buttons = [
        [
            InlineKeyboardButton(text="➖", callback_data=f"minus:{product_name}"),
            InlineKeyboardButton(text=f"{count}", callback_data="none"),
            InlineKeyboardButton(text="➕", callback_data=f"plus:{product_name}")
        ],
        [InlineKeyboardButton(text="🛒 Savatchaga qo'shish", callback_data=f"add:{product_name}:{count}")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# 4. Handlerlar

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("EVOS botiga xush kelibsiz! Taom tanlashni boshlashingiz mumkin.", reply_markup=main_menu)

@dp.message(F.text == "🍴 Menyu")
async def show_menu(message: types.Message):
    await message.answer("Kategoriyani tanlang:", reply_markup=category_menu)

@dp.message(F.text == "⬅️ Orqaga")
async def go_back(message: types.Message):
    await message.answer("Asosiy menyu:", reply_markup=main_menu)

# --- MAHSULOTLARNI YUBORISH FUNKSIYASI ---
async def send_product(message: types.Message, photo_url, caption, product_name):
    try:
        await message.answer_photo(
            photo=photo_url,
            caption=caption,
            reply_markup=get_product_keyboard(product_name),
            parse_mode="Markdown"
        )
    except Exception as e:
        # Agar rasm yuborishda xato bo'lsa (server xatosi), faqat matnni yuboramiz
        logging.error(f"Rasm xatosi: {e}")
        await message.answer(
            text=f"⚠️ {caption}",
            reply_markup=get_product_keyboard(product_name),
            parse_mode="Markdown"
        )

@dp.message(F.text == "🌯 Lavash")
async def show_lavash(message: types.Message):
    url = "https://evos.uz/images/products/lavash_standart.jpg"
    await send_product(message, url, "🌯 **Lavash Standart**\n\nNarxi: 28,000 so'm", "Lavash")

@dp.message(F.text == "🍔 Burger")
async def show_burger(message: types.Message):
    url = "https://evos.uz/images/products/gamburger.jpg"
    await send_product(message, url, "🍔 **Gamburger**\n\nNarxi: 22,000 so'm", "Burger")

@dp.message(F.text == "🥤 Ichimliklar")
async def show_drinks(message: types.Message):
    url = "https://evos.uz/images/products/coca_cola_05.jpg"
    await send_product(message, url, "🥤 **Coca-Cola 0.5L**\n\nNarxi: 10,000 so'm", "Ichimliklar")

@dp.message(F.text == "🍟 Gazaklar")
async def show_snacks(message: types.Message):
    url = "https://evos.uz/images/products/kartofel_fri.jpg"
    await send_product(message, url, "🍟 **Kartofel Fri**\n\nNarxi: 14,000 so'm", "Gazaklar")

# --- PLYUS / MINUS / SAVATCHA MANTIQI ---
@dp.callback_query(F.data.startswith("plus:"))
async def process_plus(callback: CallbackQuery):
    product = callback.data.split(":")[1]
    count = int(callback.message.reply_markup.inline_keyboard[0][1].text)
    await callback.message.edit_reply_markup(reply_markup=get_product_keyboard(product, count + 1))
    await callback.answer()

@dp.callback_query(F.data.startswith("minus:"))
async def process_minus(callback: CallbackQuery):
    product = callback.data.split(":")[1]
    count = int(callback.message.reply_markup.inline_keyboard[0][1].text)
    if count > 1:
        await callback.message.edit_reply_markup(reply_markup=get_product_keyboard(product, count - 1))
    await callback.answer()

@dp.callback_query(F.data.startswith("add:"))
async def add_to_cart(callback: CallbackQuery):
    _, product, count = callback.data.split(":")
    user_id = callback.from_user.id
    if user_id not in user_carts:
        user_carts[user_id] = []
    
    user_carts[user_id].append({"name": product, "count": int(count)})
    await callback.answer(f"✅ {product} ({count} ta) savatchaga qo'shildi!", show_alert=True)

# --- SAVATCHA BO'LIMI ---
@dp.message(F.text == "🛒 Savatcha")
async def view_cart(message: types.Message):
    user_id = message.from_user.id
    cart = user_carts.get(user_id, [])
    
    if not cart:
        await message.answer("Sizning savatchangiz hozircha bo'sh 🛒")
        return

    text = "🛒 **Savatchangizdagi mahsulotlar:**\n\n"
    total_items = 0
    for item in cart:
        text += f"• {item['name']} - {item['count']} ta\n"
        total_items += 1
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Buyurtmani tasdiqlash", callback_data="confirm_order")],
        [InlineKeyboardButton(text="🗑 Savatni tozalash", callback_data="clear_cart")]
    ])
    await message.answer(text, reply_markup=kb, parse_mode="Markdown")

@dp.callback_query(F.data == "clear_cart")
async def process_clear_cart(callback: CallbackQuery):
    user_id = callback.from_user.id
    if user_id in user_carts:
        user_carts[user_id] = []
    await callback.message.edit_text("🛒 Savatchangiz tozalandi.")
    await callback.answer()

@dp.callback_query(F.data == "confirm_order")
async def confirm_order(callback: CallbackQuery):
    user_id = callback.from_user.id
    if user_id in user_carts and user_carts[user_id]:
        user_orders[user_id] = user_carts[user_id].copy()
        user_carts[user_id] = []
        await callback.message.edit_text("✅ Buyurtmangiz qabul qilindi! Yaqin orada yetkazib beriladi.")
    else:
        await callback.answer("Savatchangiz bo'sh!")
    await callback.answer()

# --- BUYURTMALARIM BO'LIMI ---
@dp.message(F.text == "📦 Buyurtmalarim")
async def my_orders(message: types.Message):
    user_id = message.from_user.id
    orders = user_orders.get(user_id, [])
    
    if not orders:
        await message.answer("Sizda hali faol buyurtmalar yo'q.")
        return
    
    text = "📦 **Sizning oxirgi buyurtmangiz:**\n\nStatus: *Yetkazilmoqda...* 🚚\n\n"
    for item in orders:
        text += f"• {item['name']} - {item['count']} ta\n"
    await message.answer(text, parse_mode="Markdown")

# --- FIKR BILDIRISH ---
@dp.message(F.text == "✍️ Fikr bildirish")
async def feedback_start(message: types.Message):
    await message.answer("Xizmat ko'rsatish darajasini baholang:", reply_markup=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐️ 1", callback_data="f:1"), InlineKeyboardButton(text="⭐️ 2", callback_data="f:2"), 
         InlineKeyboardButton(text="⭐️ 3", callback_data="f:3"), InlineKeyboardButton(text="⭐️ 4", callback_data="f:4"), 
         InlineKeyboardButton(text="⭐️ 5", callback_data="f:5")]
    ]))

@dp.callback_query(F.data.startswith("f:"))
async def feedback_done(callback: CallbackQuery):
    stars = callback.data.split(":")[1]
    await callback.message.edit_text(f"Rahmat! Siz bizni {stars} yulduzga baholadingiz. Fikringiz biz uchun muhim!")

# --- SOZLAMALAR ---
@dp.message(F.text == "⚙️ Sozlamalar")
async def settings(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇺🇿 Tilni o'zgartirish", callback_data="set_lang")],
        [InlineKeyboardButton(text="📞 Telefonni yangilash", callback_data="set_phone")]
    ])
    await message.answer("Sozlamalar bo'limi. Tanlang:", reply_markup=kb)

# --- ISHGA TUSHIRISH ---
async def main():
    print("Bot muvaffaqiyatli ishlamoqda...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Bot to'xtatildi")