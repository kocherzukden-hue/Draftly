import traceback
from app_ui import NotionApp
import os
import sys
import chromadb # Переконайтеся, що імпорт є тут
import json

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(os.path.dirname(sys.executable), relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

# --- ВАШ КОД ДАЛІ ---
# Замініть ваш рядок на цей:
db_path = get_resource_path("ai_db")
client = chromadb.PersistentClient(path=db_path)

import os
import sys
import json


def save_note(filename, data):
    # Визначаємо шлях до папки, де лежить ваш .exe або main.py
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    # Створюємо повний шлях до файлу
    full_path = os.path.join(base_dir, filename)

    try:
        with open(full_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print(f"Файл успішно збережено за адресою: {full_path}")
    except Exception as e:
        print(f"Помилка при збереженні: {e}")


def run_app():
    try:
        app = NotionApp() # або як там називається ваш головний клас
        app.mainloop()
    except Exception:
        # Це виведе повну помилку в консоль, якщо програма впаде
        traceback.print_exc()
        #input("Програма впала! Натисніть Enter для виходу...")

if __name__ == "__main__":
    run_app()