from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message, 
    CallbackQuery, 
    InlineKeyboardMarkup, 
    InlineKeyboardButton
)

class Start:
    def __init__(self):
        self.router = Router()
        self.router.message.register(self.cmd_start, CommandStart())
        # self.router.callback_query.register(self.handle_risk_callback, F.data == "check_risk")

    async def cmd_start(self, msg: Message):
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="⚠️ Проверить риски (Risk)", 
                        callback_data="check_risk"
                    ),
                    InlineKeyboardButton(
                        text='Выгрузить/обновить отчет',
                        callback_data='update_report'
                    )
                ]
            ]
        )

        await msg.answer(
            "Привет! Я бот для мониторинга остатков.\n"
            "Нажми на кнопку ниже, чтобы проверить артикулы в зоне риска.",
            reply_markup=keyboard
        )

    async def handle_risk_callback(self, callback: CallbackQuery):
        await callback.answer("Загружаю данные...")
        await callback.message.answer("Логика проверки рисков сюда будет добавлена.")