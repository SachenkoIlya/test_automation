from pathlib import Path

def loader_sql(full_path: str | Path) -> str:
    full_path = Path(full_path)
    return full_path.read_text(encoding='utf-8')