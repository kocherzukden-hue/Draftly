# database_ui.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import theme


class KanbanWindow(tk.Toplevel):
    """Вікно Канбан-дошки із трьома колонками та можливістю перетягування."""

    def __init__(self, parent, board_id, data_storage, dark_mode=False):
        super().__init__(parent)
        self.title(f"📊 Канбан-дошка (ID: {board_id})")
        self.geometry("800x500")
        self.transient(parent)

        self.board_id = board_id
        self.storage = data_storage  # Посилання на self.pages або data_manager
        self.dark_mode = dark_mode

        # Ініціалізація даних дошки, якщо їх немає
        if "databases" not in self.storage:
            self.storage["databases"] = {}
        if board_id not in self.storage["databases"]:
            self.storage["databases"][board_id] = {
                "todo": [],
                "progress": [],
                "done": []
            }

        self.board_data = self.storage["databases"][board_id]

        # Стилізація
        self.bg_color = theme.DARK_BG_MAIN if dark_mode else theme.LIGHT_BG_MAIN
        self.fg_color = theme.DARK_TEXT_MAIN if dark_mode else theme.LIGHT_TEXT_MAIN
        self.card_bg = theme.DARK_BG_SIDEBAR if dark_mode else "#FFFFFF"
        self.border_color = theme.DARK_BORDER_COLOR if dark_mode else theme.LIGHT_BORDER_COLOR
        self.configure(bg=self.bg_color)

        # Верхня панель дій
        top_bar = tk.Frame(self, bg=self.bg_color, pady=10)
        top_bar.pack(fill=tk.X, padx=15)

        lbl_title = tk.Label(top_bar, text="📋 Управління завданнями (Канбан)", font=("Segoe UI", 12, "bold"),
                             bg=self.bg_color, fg=self.fg_color)
        lbl_title.pack(side=tk.LEFT)

        btn_add = tk.Button(top_bar, text="+ Додати завдання", font=("Segoe UI", 10), bd=0, bg=self.border_color,
                            fg=self.fg_color, padx=10, command=self.add_task)
        btn_add.pack(side=tk.RIGHT)

        # Фрейм для трьох колонок
        self.columns_frame = tk.Frame(self, bg=self.bg_color)
        self.columns_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # Назви колонок та їхні ключі
        self.cols_config = {
            "todo": {"title": "📌 Зробити", "bg": "#FFECEF" if not dark_mode else "#4A282C"},
            "progress": {"title": "⚡ В процесі", "bg": "#FFF9E6" if not dark_mode else "#4A3F28"},
            "done": {"title": "✅ Виконано", "bg": "#E6F7ED" if not dark_mode else "#224A32"}
        }

        self.listboxes = {}
        self.render_board()

    def render_board(self):
        """Очищає та повністю перемальовує дошку."""
        for widget in self.columns_frame.winfo_children():
            widget.destroy()

        for col_key, config in self.cols_config.items():
            # Контейнер колонки
            col_frame = tk.Frame(self.columns_frame, bg=config["bg"], bd=1, relief=tk.SOLID, highlightthickness=0)
            col_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

            # Заголовок колонки
            lbl_col = tk.Label(col_frame, text=config["title"], font=("Segoe UI", 11, "bold"), bg=config["bg"],
                               fg=self.fg_color, pady=8)
            lbl_col.pack(fill=tk.X)

            # Список карток
            box = tk.Listbox(col_frame, font=("Segoe UI", 10), bd=0, bg=self.card_bg, fg=self.fg_color,
                             selectbackground=self.border_color, selectforeground=self.fg_color, highlightthickness=0)
            box.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

            # Заповнення даними
            for task in self.board_data[col_key]:
                box.insert(tk.END, f" 📄 {task}")

            self.listboxes[col_key] = box

            # Біндінги для перетягування (Drag & Drop між колонками)
            box.bind("<Button-1>", lambda e, k=col_key: self.on_start_drag(e, k))
            box.bind("<ButtonRelease-1>", lambda e, k=col_key: self.on_end_drag(e, k))

    def add_task(self):
        task_text = simpledialog.askstring("Нове завдання", "Введіть текст завдання:")
        if task_text:
            self.board_data["todo"].append(task_text)
            self.render_board()

    def on_start_drag(self, event, from_col):
        widget = event.widget
        index = widget.nearest(event.y)
        if widget.size() > 0 and index >= 0:
            self.dragged_item = (from_col, index, self.board_data[from_col][index])
        else:
            self.dragged_item = None

    def on_end_drag(self, event, to_col):
        if hasattr(self, 'dragged_item') and self.dragged_item:
            from_col, index, task_text = self.dragged_item

            # 1. Визначаємо точні координати миші на екрані в момент відпускання
            x_root = event.x_root
            y_root = event.y_root

            real_to_col = None

            # 2. Проходимо по всіх трьох Listbox і шукаємо, в чиї межі потрапила мишка
            for col_key, box in self.listboxes.items():
                # Отримуємо координати лівого верхнього кута та розміри віджета на екрані
                box_x = box.winfo_rootx()
                box_y = box.winfo_rooty()
                box_w = box.winfo_width()
                box_h = box.winfo_height()

                # Перевіряємо, чи знаходиться курсор всередині цього Listbox
                if box_x <= x_root <= (box_x + box_w) and box_y <= y_root <= (box_y + box_h):
                    real_to_col = col_key
                    break

            # Якщо мишку відпустили над якоюсь із колонок і це НОВА колонка
            if real_to_col and from_col != real_to_col:
                # Видаляємо зі старої колонки, додаємо в нову
                self.board_data[from_col].pop(index)
                self.board_data[real_to_col].append(task_text)
                self.render_board()

                # Автозбереження в JSON
                if hasattr(self.master, "auto_save"):
                    self.master.auto_save()
            else:
                # Якщо кинули повз або в ту ж колонку — просто оновлюємо вигляд
                self.render_board()

            self.dragged_item = None


class SimpleListWindow(tk.Toplevel):
    """Вікно спрощеної таблиці/списку завдань із чекбоксами."""

    def __init__(self, parent, list_id, data_storage, dark_mode=False):
        super().__init__(parent)
        self.title(f"📝 Список проектів (ID: {list_id})")
        self.geometry("500x400")
        self.transient(parent)

        self.list_id = list_id
        self.storage = data_storage
        self.dark_mode = dark_mode

        if "databases" not in self.storage:
            self.storage["databases"] = {}
        if list_id not in self.storage["databases"]:
            self.storage["databases"][list_id] = []

        self.list_data = self.storage["databases"][list_id]

        self.bg_color = theme.DARK_BG_MAIN if dark_mode else theme.LIGHT_BG_MAIN
        self.fg_color = theme.DARK_TEXT_MAIN if dark_mode else theme.LIGHT_TEXT_MAIN
        self.border_color = theme.DARK_BORDER_COLOR if dark_mode else theme.LIGHT_BORDER_COLOR
        self.configure(bg=self.bg_color)

        # Інтерфейс списку
        top_bar = tk.Frame(self, bg=self.bg_color, pady=10)
        top_bar.pack(fill=tk.X, padx=15)

        btn_add = tk.Button(top_bar, text="+ Додати елемент", font=("Segoe UI", 10), bd=0, bg=self.border_color,
                            fg=self.fg_color, padx=10, command=self.add_item)
        btn_add.pack(side=tk.RIGHT)

        self.main_frame = tk.Frame(self, bg=self.bg_color)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self.render_list()

    def render_list(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        for idx, item in enumerate(self.list_data):
            item_frame = tk.Frame(self.main_frame, bg=self.bg_color, pady=4)
            item_frame.pack(fill=tk.X)

            status = "☑" if item["done"] else "☐"
            btn_check = tk.Button(item_frame, text=status, font=("Segoe UI", 12), bd=0, bg=self.bg_color,
                                  fg=theme.ACCENT_COLOR, command=lambda i=idx: self.toggle_item(i))
            btn_check.pack(side=tk.LEFT)

            lbl_text = tk.Label(item_frame, text=item["text"],
                                font=("Segoe UI", 10, "overstrike" if item["done"] else "normal"), bg=self.bg_color,
                                fg=self.fg_color)
            lbl_text.pack(side=tk.LEFT, padx=10)

            btn_del = tk.Button(item_frame, text="🗑️", font=("Segoe UI", 9), bd=0, bg=self.bg_color, fg="red",
                                command=lambda i=idx: self.delete_item(i))
            btn_del.pack(side=tk.RIGHT)

    def add_item(self):
        text = simpledialog.askstring("Новий рядок", "Введіть назву завдання чи проекту:")
        if text:
            self.list_data.append({"text": text, "done": False})
            self.render_list()

    def toggle_item(self, idx):
        self.list_data[idx]["done"] = not self.list_data[idx]["done"]
        self.render_list()

    def delete_item(self, idx):
        self.list_data.pop(idx)
        self.render_list()