import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from database import db, sql

TOKEN = "8926437180:AAGP9GHoHfhUYdqD0r351FGaWFDROMKgYwM"
USER_BOT_TOKEN = "8840864571:AAFacYXDGqSJ352sRmJn2vHlRnHf28n8JjI"

bot = Bot(token=TOKEN)
user_bot = Bot(token=USER_BOT_TOKEN)

dp = Dispatcher()


@dp.message()
async def panel(message: Message):

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📥 Bronlar", callback_data="list")]
        ]
    )

    await message.answer("Admin panel", reply_markup=kb)


@dp.callback_query(F.data == "list")
async def list(callback: CallbackQuery):

    sql.execute("SELECT * FROM bookings WHERE status='pending'")
    rows = sql.fetchall()

    for r in rows:

        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="✅ Accept", callback_data=f"a_{r[0]}"),
                    InlineKeyboardButton(text="❌ Reject", callback_data=f"r_{r[0]}")
                ]
            ]
        )

        await callback.message.answer(
            f"👤 {r[2]}\n📱 {r[3]}\n💻 {r[4]} | {r[5]} | {r[6]}",
            reply_markup=kb
        )

    await callback.answer()


@dp.callback_query(F.data.startswith("a_"))
async def accept(callback: CallbackQuery):

    id = callback.data.split("_")[1]

    sql.execute("SELECT user_id FROM bookings WHERE id=?", (id,))
    user = sql.fetchone()[0]

    sql.execute("UPDATE bookings SET status='accepted' WHERE id=?", (id,))
    db.commit()

    await user_bot.send_message(user, "✅ Tasdiqlandi!")
    await callback.answer()


@dp.callback_query(F.data.startswith("r_"))
async def reject(callback: CallbackQuery):

    id = callback.data.split("_")[1]

    sql.execute("SELECT user_id FROM bookings WHERE id=?", (id,))
    user = sql.fetchone()[0]

    sql.execute("UPDATE bookings SET status='rejected' WHERE id=?", (id,))
    db.commit()

    await user_bot.send_message(user, "❌ Rad etildi!")
    await callback.answer()


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())