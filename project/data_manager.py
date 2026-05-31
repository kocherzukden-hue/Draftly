# data_manager.py
import json
import os

DB_FILE = "draftly_pages.json"


def load_pages():
    """Завантажує сторінки. Якщо файлу немає — створює дефолтну структуру зі стилями."""
    if not os.path.exists(DB_FILE):
        default_data = {
            "Головна сторінка": {
                "blocks": [
                    {"text": "Ласкаво просимо до Draftly!", "tags": ["H1"]},
                ],
                "parent": None
            }
        }
        save_pages(default_data)
        return default_data

    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


def save_pages(data):
    """Зберігає структуру сторінок у JSON."""
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)