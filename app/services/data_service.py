import csv
from functools import lru_cache
from pathlib import Path

from app.config import BASE_DIR


DATA_FILE = BASE_DIR / "data" / "campus_data.csv"


@lru_cache(maxsize=1)
def load_knowledge() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def clear_knowledge_cache() -> None:
    load_knowledge.cache_clear()


def save_knowledge(rows: list[dict]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["id", "category", "question", "answer", "source", "keywords"]
    with DATA_FILE.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    clear_knowledge_cache()


def categories() -> list[str]:
    return sorted({row.get("category", "") for row in load_knowledge() if row.get("category")})
