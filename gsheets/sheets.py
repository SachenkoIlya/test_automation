import os
import json
import gspread
from gspread.utils import a1_to_rowcol, rowcol_to_a1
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

    start_row, start_col = a1_to_rowcol(cell_range)
   
    num_rows = len(data)
    num_cols = len(data[0]) if data else 1

    # 2. Вычисляем конечную ячейку
    end_row = start_row + num_rows - 1
    end_col = start_col + num_cols - 1
    end_cell = rowcol_to_a1(end_row, end_col)

    # 3. Формируем правильный диапазон (например, "D14:I27")
    update_range = f"{cell_range}:{end_cell}"

    # 4. Очистка (опционально, можно использовать тот же update_range)
    existing_values = worksheet.get_all_values()
    if existing_values and any(row for row in existing_values):
        print(f"Очищаем диапазон: {update_range}")
        worksheet.batch_clear([update_range])

    # 5. Запись
    print(f"Записываем {num_rows} строк в диапазон {update_range}...")
    worksheet.update(
        values=data,
        range_name=update_range,
        value_input_option='USER_ENTERED'
    )