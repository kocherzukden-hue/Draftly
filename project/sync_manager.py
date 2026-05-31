# sync_manager.py
import os
import shutil
import json
from datetime import datetime
from tkinter import messagebox


class SyncManager:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.backup_dir = "backups"

        # Створюємо папки, якщо їх немає
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)

    def create_local_backup(self):
        """Створює ZIP-архів поточної папки з даними сторінок."""
        try:
            # Формуємо ім'я файлу на основі поточної дати та часу
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            backup_filename = f"notion_backup_{timestamp}"
            backup_path = os.path.join(self.backup_dir, backup_filename)

            # Архівуємо папку data в формат .zip
            shutil.make_archive(backup_path, 'zip', self.data_dir)

            messagebox.showinfo("Резервна копія", f"Бекіп успішно створено!\nФайл: {backup_filename}.zip")
            return True
        except Exception as e:
            messagebox.showerror("Помилка бекапу", f"Не вдалося створити копію: {e}")
            return False

    def sync_to_cloud_gist(self, all_pages_data, github_token, gist_id=None):
        """
        Синхронізація з хмарою через GitHub Gist (псевдо-хмара).
        Потребує Personal Access Token від GitHub.
        """
        import urllib.request

        if not github_token:
            messagebox.showwarning("Синхронізація", "Будь ласка, вкажіть ваш GitHub Token у налаштуваннях.")
            return None

        # Формуємо JSON-дані для відправки на GitHub API
        url = "https://api.github.com/gists"
        if gist_id:
            url += f"/{gist_id}"  # Якщо Gist уже існує, оновлюємо його (метод PATCH)
            method = "PATCH"
        else:
            method = "POST"

        headers = {
            "Authorization": f"token {github_token}",
            "Accept": "application/vnd.github.v3+json",
            "Content-Type": "application/json"
        }

        # Пакуємо всі наші сторінки в один файл для збереження в Gist
        payload = {
            "description": "Notion Ultimate Cloud Sync Data",
            "public": False,
            "files": {
                "notion_data.json": {
                    "content": json.dumps(all_pages_data, ensure_ascii=False, indent=4)
                }
            }
        }

        try:
            req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method=method)
            with urllib.request.urlopen(req) as response:
                res_data = json.loads(response.read().decode('utf-8'))
                new_gist_id = res_data["id"]
                messagebox.showinfo("Хмара", "Дані успішно синхронізовано з хмарою!")
                return new_gist_id  # Повертаємо ID, щоб зберегти його для майбутніх оновлень
        except Exception as e:
            messagebox.showerror("Помилка хмари", f"Синхронізація перервана: {e}")
            return None