import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton
)
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

from database import db, sql

TOKEN = "8840864571:AAFacYXDGqSJ352sRmJn2vHlRnHf28n8JjI"
ADMIN_ID = 6137921070

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())


class Booking(StatesGroup):
    pc = State()
    day = State()
    time = State()
    phone = State()


# START
@dp.message(CommandStart())
async def start(message: Message):

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎮 Bron qilish", callback_data="start")]
        ]
    )

    await message.answer("Kompyuter bron bot", reply_markup=kb)


# PC LIST
@dp.callback_query(F.data == "start")
async def start_booking(callback: CallbackQuery, state: FSMContext):

    pcs = [
        [InlineKeyboardButton(text=f"PC {i}", callback_data=f"pc_PC{i}")]
        for i in range(1, 31)
    ]

    kb = InlineKeyboardMarkup(inline_keyboard=pcs)

    await callback.message.answer("PC tanlang:", reply_markup=kb)
    await state.set_state(Booking.pc)
    await callback.answer()


# PC
@dp.callback_query(Booking.pc)
async def pc(callback: CallbackQuery, state: FSMContext):

    pc = callback.data.split("_")[1]
    await state.update_data(pc=pc)

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="15-may", callback_data="day_15")],
            [InlineKeyboardButton(text="16-may", callback_data="day_16")]
        ]
    )

    await callback.message.answer("Sanani tanlang:", reply_markup=kb)
    await state.set_state(Booking.day)
    await callback.answer()


# DAY
@dp.callback_query(Booking.day)
async def day(callback: CallbackQuery, state: FSMContext):

    day = callback.data.split("_")[1]
    await state.update_data(day=day)

    times = [f"{h:02d}:00" for h in range(0, 24)]

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t, callback_data=f"time_{t}")]
            for t in times
        ]
    )

    await callback.message.answer("Vaqtni tanlang:", reply_markup=kb)
    await state.set_state(Booking.time)
    await callback.answer()


# TIME
@dp.callback_query(Booking.time)
async def time(callback: CallbackQuery, state: FSMContext):

    time = callback.data.split("_")[1]
    await state.update_data(time=time)

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Telefon yuborish", request_contact=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await callback.message.answer("Telefon yuboring:", reply_markup=kb)
    await state.set_state(Booking.phone)
    await callback.answer()


# SAVE + ADMINGA YUBORISH
@dp.message(Booking.phone)
async def phone(message: Message, state: FSMContext):

    data = await state.get_data()

    phone = message.contact.phone_number if message.contact else message.text

    username = message.from_user.username
    username = f"@{username}" if username else "yo‘q"

    sql.execute("""
        INSERT INTO bookings(user_id, username, phone, computer, day, time, status)
        VALUES(?, ?, ?, ?, ?, ?, ?)
    """,
    (
        message.from_user.id,
        username,
        phone,
        data["pc"],
        data["day"],
        data["time"],
        "pending"
    ))

    db.commit()

    # 🔥 FAOQAT ADMINGA
    await bot.send_message(
        ADMIN_ID,
        f"📥 Yangi bron!\n\n"
        f"👤 {message.from_user.full_name}\n"
        f"🔗 {username}\n"
        f"📱 {phone}\n"
        f"💻 {data['pc']} | {data['day']} | {data['time']}"
    )

    await message.answer("✅ Yuborildi!")
    await state.clear()


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())