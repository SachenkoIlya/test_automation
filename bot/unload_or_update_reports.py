from main import load_data
from database.db import get_weekly_report
from gsheets.sheets  import export_to_google_sheets
from aiogram.types import CallbackQuery
from aiogram import Router, F
import asyncio 

class UnloadOrUpdateReports:
    def __init__(self):
        self.router = Router()  
        self.router.callback_query.register(self.get_days_stocks, F.data == "update_report")

    @staticmethod
    def prepare_data(rows: list[dict]) -> list[list]:
        headers = [
            "Артикул", "Остаток", "Заказы (без отмен)", "Отмены", 
            "Выкупы", "Возвраты", "% Выкупа", "К оплате"
        ]
        data = [
            [  
                r['supplier_article'],
                r['total_stocks'],
                r['non_cancelled_order'],
                r['cancelled_order'],
                r['ransom'],
                r['sale_return'],
                r['percent_ransom'],
                r['for_pay']
            ]
        for r in rows
        ]
        return [headers] + data

        
    async def get_days_stocks(self, callback: CallbackQuery):
        await callback.answer("Запускаю обновление отчета...")

        msg = await callback.message.answer("⏳ Формирую отчет и выгружаю в Google Sheets...")
        
        rows = await asyncio.to_thread(get_weekly_report)
        
        if not rows:
            await asyncio.to_thread(load_data)
            rows = await asyncio.to_thread(get_weekly_report)


        if not rows:
            await msg.edit_text("⚠️ Нет данных для выгрузки.")
            return
        
        prepare_rows = self.prepare_data(rows)
        asyncio.create_task(self._proccess_and_upload(prepare_rows))
        

    async def _proccess_and_upload(self, prepare_rows: list[list]):
        await asyncio.to_thread(export_to_google_sheets, prepare_rows)