import asyncio
import csv
import os
from datetime import datetime
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
    FSInputFile,
)

# --- SOZLAMALAR ---
BOT_TOKEN = "8867838771:AAFGUQkHT5NNsfJ8YpTZppJ7--K2xKL09ns"
ADMIN_ID = 7396392871
CSV_FILE = "davomat.csv"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


class Davomat(StatesGroup):
    ism = State()
    familiya = State()
    guruh = State()
    forma = State()


def init_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Sana va vaqt", "Ism", "Familiya", "Guruh", "Forma", "Telegram ID"])


@dp.message(CommandStart())
async def start_cmd(message: Message, state: FSMContext):
    await state.clear()
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📝 Davomatdan o'tish")]],
        resize_keyboard=True,
    )
    if message.from_user.id == ADMIN_ID:
        kb.keyboard.append([KeyboardButton(text="📊 Hisobotni yuklab olish (CSV)")])
    await message.answer(
        "Assalomu alaykum! Davomatdan o'tish uchun pastdagi tugmani bosing.",
        reply_markup=kb,
    )


@dp.message(F.text == "📊 Hisobotni yuklab olish (CSV)")
async def send_csv(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Bu buyruq faqat o'qituvchi (admin) uchun.")
        return
    if not os.path.exists(CSV_FILE):
        await message.answer("Hali hech kim davomatdan o'tmagan.")
        return
    await message.answer_document(FSInputFile(CSV_FILE), caption="📊 Davomat ro'yxati")


@dp.message(F.text == "📝 Davomatdan o'tish")
async def begin_attendance(message: Message, state: FSMContext):
    await state.set_state(Davomat.ism)
    await message.answer("1/4. Ismingizni kiriting:", reply_markup=ReplyKeyboardRemove())


@dp.message(Davomat.ism)
async def get_ism(message: Message, state: FSMContext):
    await state.update_data(ism=message.text.strip())
    await state.set_state(Davomat.familiya)
    await message.answer("2/4. Familiyangizni kiriting:")


@dp.message(Davomat.familiya)
async def get_familiya(message: Message, state: FSMContext):
    await state.update_data(familiya=message.text.strip())
    await state.set_state(Davomat.guruh)
    await message.answer("3/4. Guruhingizni kiriting (masalan: PHY001):")


@dp.message(Davomat.guruh)
async def get_guruh(message: Message, state: FSMContext):
    await state.update_data(guruh=message.text.strip())
    await state.set_state(Davomat.forma)
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="✅ Ha"), KeyboardButton(text="❌ Yo'q")]],
        resize_keyboard=True,
    )
    await message.answer("4/4. Formadamisiz?", reply_markup=kb)


@dp.message(Davomat.forma, F.text.in_({"✅ Ha", "❌ Yo'q"}))
async def get_forma(message: Message, state: FSMContext):
    data = await state.get_data()
    forma = "Ha" if "Ha" in message.text else "Yo'q"
    vaqt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    user_id = message.from_user.id

    with open(CSV_FILE, mode="a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([vaqt, data["ism"], data["familiya"], data["guruh"], forma, user_id])

    matn = (
        f"🆕 <b>Yangi davomat!</b>\n\n"
        f"👤 <b>Ism:</b> {data['ism']} {data['familiya']}\n"
        f"👥 <b>Guruh:</b> {data['guruh']}\n"
        f"👔 <b>Forma:</b> {forma}\n"
        f"🕒 <b>Vaqt:</b> {vaqt}"
    )
    try:
        await bot.send_message(ADMIN_ID, matn, parse_mode="HTML")
    except Exception as e:
        print(f"Adminga xabar yuborishda xato: {e}")

    await state.clear()
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📝 Davomatdan o'tish")]],
        resize_keyboard=True,
    )
    await message.answer(
        f"✅ Rahmat, {data['ism']}! Davomatingiz saqlandi ({vaqt}).",
        reply_markup=kb,
    )


@dp.message(Davomat.forma)
async def wrong_forma(message: Message):
    await message.answer("Iltimos, pastdagi «✅ Ha» yoki «❌ Yo'q» tugmasini bosing.")


async def main():
    init_csv()
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
