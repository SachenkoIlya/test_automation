import os
import json
import gspread
from gspread.utils import rowcol_to_a1
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

import re

def parse_sheet_url() -> tuple[str, int, str]:
    url = os.getenv('google_sheets')
    # 1. ID таблицы
    match_id = re.search(r"/d/([a-zA-Z0-9-_]+)", url)
    if not match_id:
        raise ValueError("Неверная ссылка на таблицу")
    spreadsheet_id = match_id.group(1)

    # 2. GID листа
    match_gid = re.search(r"gid=(\d+)", url)
    gid = int(match_gid.group(1)) if match_gid else 0

    # 3. Диапазон (ячейка)
    match_range = re.search(r"range=([a-zA-Z0-9:]+)", url)
    cell_range = match_range.group(1) if match_range else "A1"

    return spreadsheet_id, gid, cell_range



def export_to_google_sheets(data: list[list]):
    """
    Выгружает список списков в Google Sheets.
    Перезаписывает данные начиная с A1.
    """
    if not data:
        print("Нет данных для выгрузки.")
        return

    path = Path("gsheets", "creds.json")

    with open(path, 'r', encoding='utf-8') as f:
        creds_info = json.load(f)
    
    # Используем service_account_from_dict и только нужный scope (без Drive)
    gc = gspread.service_account_from_dict(
        creds_info, 
        scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )

    # 2. Парсим ссылку и открываем таблицу
    spreadsheet_id, sheet_gid, cell_range = parse_sheet_url()
    sh = gc.open_by_key(spreadsheet_id)
    worksheet = sh.get_worksheet_by_id(sheet_gid)

    # 3. Проверяем, есть ли данные на листе
    existing_values = worksheet.get_all_values()
    
    if existing_values and any(row for row in existing_values):
        num_rows = len(data)
        num_cols = len(data[0]) if data else 1
        
        # Формируем A1-нотацию для конца диапазона, используя gspread.utils
        end_cell = rowcol_to_a1(num_rows, num_cols)
        clear_range = f"A1:{end_cell}"
        
        print(f"Очищаем диапазон: {clear_range}")
        worksheet.batch_clear([clear_range])

    # 4. Батчевая запись новых данных начиная с A1
    print(f"Записываем {len(data)} строк в лист {sheet_gid}...")
    
    # Формируем диапазон: от A1 до конца наших данных
    num_rows = len(data)
    num_cols = len(data[0]) if data else 1
    end_cell = rowcol_to_a1(num_rows, num_cols)
    update_range = f"A1:{end_cell}"
    
    # Подготовка запроса для batch_update
    data_to_update = [
        {
            "range": update_range,  # например, 'A1:H10'
            "values": data          # ваш список списков
        }
    ]
    
    # Выполняем батчевое обновление
    worksheet.batch_update(data_to_update)
    
    print("Выгрузка завершена успешно!")