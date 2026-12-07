from aiogram.types import Message
from aiogram import Router
from database.db import get_days_of_supply
import asyncio
import asyncio
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.types import (
    CallbackQuery, 
    InlineKeyboardMarkup, 
    InlineKeyboardButton
)



class SendMessage:
    def __init__(self):
        self.router = Router()
        self.router.callback_query.register(self.get_days_stocks, F.data == "check_risk")

    async def get_days_stocks(self, callback: CallbackQuery):
        await callback.answer("Загружаю данные...")

        try:
            rows = await asyncio.to_thread(get_days_of_supply)
        except Exception as e:
            await callback.message.answer(f"Ошибка при запросе к БД: {e}")
            return

        risk_rows = [
            r for r in rows 
            if r["stock_in_days"] is not None and r["stock_in_days"] < 14
        ]

        if not risk_rows:
            await callback.message.answer("Артикулов в зоне риска нет. Всё в порядке! ✅")
            return

        risk_rows.sort(key=lambda r: r["stock_in_days"])

        lines = ["⚠️ <b>Артикулы в зоне риска:</b>\n"]
        for row in risk_rows:
            lines.append(
                f"• <code>{row['supplier_article']}</code> — "
                f"остаток: {row['quantity']}, "
                f"запас: <b>{row['stock_in_days']} дн.</b>"
            )
        
        text = "\n".join(lines)

        refresh_keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🔄 Обновить данные", 
                        callback_data="check_risk"
                    )
                ]
            ]
        )
        await callback.message.answer(
            text, 
            parse_mode="HTML",
            reply_markup=refresh_keyboard  # <--- Вот здесь добавляем клавиатуру
        )