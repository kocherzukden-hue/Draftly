import languages
import hashlib
import keyboard
import shutil
from ai_helper import AIHelper
import ui_utils
import editor_ui
import os
import io
import requests
from PIL import Image, ImageTk
import re
import tkinter as tk
from tkinter import messagebox, colorchooser, filedialog, simpledialog, ttk
import theme
import data_manager
import database_ui  # Імпортуємо наш функціонал дошок та списків
import sync_manager
from calendar_window import CalendarWindow
import random
from windows import CoverPickerWindow



class EmojiPicker(tk.Toplevel):
    """Вікно вибору емодзі для іконки сторінки."""

    def __init__(self, parent, on_select_callback, dark_mode=False):
        super().__init__(parent)
        self.title("Оберіть іконку")
        self.geometry("320x245")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_select_callback = on_select_callback

        self.emoji_list = [
            "📝", "🚀", "📅", "💡", "🎯", "📚", "💻", "🎨",
            "🏡", "🚗", "🥑", "🏋️", "💵", "📈", "🌍", "🔥",
            "✅", "⭐", "📌", "🔑", "🛠️", "🍿", "🎧", "✈️"
        ]
        bg_color = theme.DARK_BG_MAIN if dark_mode else theme.LIGHT_BG_MAIN
        fg_color = theme.DARK_TEXT_MAIN if dark_mode else theme.LIGHT_TEXT_MAIN
        self.configure(bg=bg_color)

        lbl = tk.Label(self, text="Популярні іконки", font=("Segoe UI", 10, "bold"), bg=bg_color, fg=fg_color)
        lbl.pack(pady=10)
        grid_frame = tk.Frame(self, bg=bg_color)
        grid_frame.pack(padx=10, pady=5)

        for idx, emoji in enumerate(self.emoji_list):
            row = idx // 6
            col = idx % 6
            btn = tk.Button(
                grid_frame, text=emoji, font=("Segoe UI", 14), bd=0,
                bg=theme.DARK_BG_SIDEBAR if dark_mode else theme.LIGHT_BG_SIDEBAR,
                fg=fg_color, activebackground=theme.DARK_BORDER_COLOR if dark_mode else theme.LIGHT_BORDER_COLOR,
                width=3, height=1, command=lambda e=emoji: self.select_emoji(e)
            )
            btn.grid(row=row, column=col, padx=4, pady=4)

    def select_emoji(self, emoji):
        self.on_select_callback(emoji)
        self.destroy()


class SlashMenu(tk.Toplevel):
    """Спливаюче меню команд, яке з'являється при введенні '/'."""

    def __init__(self, parent, text_widget, on_select_callback, dark_mode=False):
        super().__init__(parent)
        self.text_widget = text_widget
        self.on_select_callback = on_select_callback

        self.overrideredirect(True)
        self.attributes("-topmost", True)

        bg_color = theme.DARK_BG_SIDEBAR if dark_mode else theme.LIGHT_BG_SIDEBAR
        fg_color = theme.DARK_TEXT_MAIN if dark_mode else theme.LIGHT_TEXT_MAIN
        hover_bg = theme.DARK_BORDER_COLOR if dark_mode else theme.LIGHT_BORDER_COLOR

        self.configure(bg=bg_color, bd=1, highlightbackground=hover_bg, highlightthickness=1)

        self.commands = [
            {"title": "Heading 1", "desc": "Великий заголовок", "tag": "H1"},
            {"title": "Heading 2", "desc": "Середній заголовок", "tag": "H2"},
            {"title": "Heading 3", "desc": "Малий заголовок", "tag": "H3"},
            {"title": "To-do list", "desc": "Список завдань з чекбоксом", "tag": "TODO"},
            {"title": "Bullet list", "desc": "Маркований список", "tag": "BULLET"}
        ]

        self.buttons = []
        self.selected_index = 0

        for idx, cmd in enumerate(self.commands):
            frame = tk.Frame(self, bg=bg_color, padx=10, pady=5, cursor="hand2")
            frame.pack(fill=tk.X)

            lbl_title = tk.Label(frame, text=cmd["title"], font=("Segoe UI", 10, "bold"), bg=bg_color, fg=fg_color,
                                 anchor="w")
            lbl_title.pack(fill=tk.X)

            lbl_desc = tk.Label(frame, text=cmd["desc"], font=("Segoe UI", 8), bg=bg_color,
                                fg=theme.DARK_TEXT_MUTED if dark_mode else theme.LIGHT_TEXT_MUTED, anchor="w")
            lbl_desc.pack(fill=tk.X)

            frame.bind("<Button-1>", lambda e, tag=cmd["tag"]: self.select_command(tag))
            lbl_title.bind("<Button-1>", lambda e, tag=cmd["tag"]: self.select_command(tag))
            lbl_desc.bind("<Button-1>", lambda e, tag=cmd["tag"]: self.select_command(tag))

            frame.bind("<Enter>", lambda e, i=idx: self.highlight_item(i))
            self.buttons.append((frame, lbl_title, lbl_desc, bg_color, hover_bg))

        self.highlight_item(0)
        self.position_menu()

        self.text_widget.bind("<KeyPress-Up>", self.move_up, add="+")
        self.text_widget.bind("<KeyPress-Down>", self.move_down, add="+")
        self.text_widget.bind("<Return>", self.press_enter, add="+")
        self.text_widget.bind("<Escape>", lambda e: self.destroy(), add="+")
        self.text_widget.bind("<Button-1>", lambda e: self.destroy(), add="+")

    def position_menu(self):
        try:
            if self.text_widget.winfo_exists():
                self.update_idletasks()
                bbox = self.text_widget.bbox(tk.INSERT)
                if bbox:
                    x, y, width, height = bbox
                    root_x = self.text_widget.winfo_rootx() + x
                    root_y = self.text_widget.winfo_rooty() + y + height + 5
                    self.geometry(f"220x230+{root_x}+{root_y}")
                else:
                    self.destroy()
        except tk.TclError:
            self.destroy()

    def highlight_item(self, index):
        self.selected_index = index
        for i, (frame, lbl_t, lbl_d, bg, hover) in enumerate(self.buttons):
            current_bg = hover if i == index else bg
            frame.configure(bg=current_bg)
            lbl_t.configure(bg=current_bg)
            lbl_d.configure(bg=current_bg)

    def move_up(self, event):
        new_idx = (self.selected_index - 1) % len(self.commands)
        self.highlight_item(new_idx)
        return "break"

    def move_down(self, event):
        new_idx = (self.selected_index + 1) % len(self.commands)
        self.highlight_item(new_idx)
        return "break"

    def press_enter(self, event):
        tag = self.commands[self.selected_index]["tag"]
        self.select_command(tag)
        return "break"

    def select_command(self, tag):
        self.on_select_callback(tag)
        self.destroy()

    def destroy(self):
        try:
            if hasattr(self, 'text_widget') and self.text_widget.winfo_exists():
                self.text_widget.unbind("<KeyPress-Up>")
                self.text_widget.unbind("<KeyPress-Down>")
                self.text_widget.unbind("<Return>")
        except (tk.TclError, AttributeError):
            pass
        try:
            super().destroy()
        except tk.TclError:
            pass


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Draftly")
        self.lang = "uk"  # Початкова мова

        # Тут ви створюєте всі ваші інтерфейси (sidebar, text area тощо)
        self.setup_ui()

    def setup_ui(self):
        # Наприклад, створення логотипу
        self.lbl_logo = tk.Label(self.root, text=languages.data[self.lang]["title"])
        self.lbl_logo.pack()

class NotionApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Draftly")
        self.geometry("1100x780")

        self.translatable_widgets = []

        self.toolbar_buttons = {}
        self.lang = "uk"  # Мова за замовчуванням
        self.lang_data = languages.data  # Завантажуємо словник

        # 1. Ініціалізація менеджерів та стану
        self.sync_mgr = sync_manager.SyncManager()
        self.github_token = ""
        self.cloud_gist_id = None
        self.is_loading = False
        self.dark_mode = False
        self.dragged_item_id = None
        self.bind("<F11>", self.toggle_zen_mode)

        # 2. Бінди клавіатури
        self.bind("<Control-k>", self.show_command_palette)
        self.bind("<Control-n>", lambda e: self.add_main_page())
        self.bind("<Control-s>", lambda e: self.auto_save())

        keyboard.add_hotkey('ctrl+shift+i', self.paste_image_from_clipboard)
        keyboard.add_hotkey('ctrl+m', self.on_ctrl_m_action)


        # 3. Завантаження даних
        self.pages = data_manager.load_pages()
        self.validate_pages_data()

        if not self.pages:
            self.pages = {"Головна": {
                "blocks": [{"text": "", "tags": []}],
                "parent": None,
                "icon": "📝",
                "cover": theme.DEFAULT_COVER,
                "is_favorite": False
            }}
            data_manager.save_pages(self.pages)

        self.current_page = list(self.pages.keys())[0]

        # 4. Ініціалізація теми ТУТ (щоб self.colors існував для UI)
        theme_name = "dark" if self.dark_mode else "light"
        self.colors = theme.THEMES[theme_name]

        # 5. Побудова UI
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.setup_ui()

        self.txt_content.bind("<KeyRelease>", self.on_key_release)

        # 6. AI Ініціалізація
        self.ai = AIHelper()
        self.ai_panel_visible = False
        self._setup_ai_panel()

        # 7. Фінальні штрихи
        self.load_page_content(self.current_page)
        self.apply_theme()

    def setup_global_shortcuts(self):
        keyboard.add_hotkey('ctrl+shift+i', lambda: self.paste_image_from_clipboard())

    def validate_pages_data(self):
        """Валідація структури даних сторінок"""
        for name, info in self.pages.items():
            if "content" in info:
                self.pages[name] = {
                    "blocks": [{"text": info["content"], "tags": []}],
                    "parent": None,
                    "icon": "📄",
                    "cover": theme.DEFAULT_COVER,
                    "is_favorite": False
                }
            info.setdefault("icon", "📄" if info.get("parent") else "📝")
            info.setdefault("cover", theme.DEFAULT_COVER)
            info.setdefault("is_favorite", False)
            info.setdefault("parent", None)



    def universal_bind_handler(self, event):
        # Визначаємо, чи затиснуті модифікатори
        is_ctrl = bool(event.state & 0x4)
        is_shift = bool(event.state & 0x1)

        if is_ctrl:
            # 1. ОБРОБКА КЛАВІШІ H / Р (фізичний код 72) — ДОВІДКА
            if event.keycode == 72:
                self.show_hotkeys_help()
                return "break"  # Блокуємо стандартну дію, щоб не друкувалися зайві символи

            # 2. Жирний текст (Ctrl + B / И)
            elif event.keycode == 66:
                self.toggle_tag("bold")
                return "break"

            # 3. ОБРОБКА КЛАВІШІ I / Ш (фізичний код 73) — КУРСИВ АБО КАРТИНКА
            elif event.keycode == 73:
                if is_shift:  # Ctrl + Shift + I (або Ш) — вставка фото
                    self.paste_image_from_clipboard()
                    return "break"
                else:  # Просто Ctrl + I (або Ш) — курсив
                    self.toggle_tag("italic")
                    return "break"

            # 4. Підкреслення (Ctrl + U / Г)
            elif event.keycode == 85:
                self.toggle_tag("underline")
                return "break"

            # 5. UNDO (Ctrl + Z / Я)
            elif event.keycode == 90:
                try:
                    self.txt_content.edit_undo()
                except tk.TclError:
                    pass
                return "break"

            # 6. REDO (Ctrl + Y / Н)
            elif event.keycode == 89:
                try:
                    self.txt_content.edit_redo()
                except tk.TclError:
                    pass
                return "break"

    def show_loader(self, message="Синхронізація..."):
        """Показує анімований індикатор у статус-барі"""
        self.is_loading = True
        frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

        def animate(i=0):
            if self.is_loading:
                self.lbl_stats.config(text=f"{frames[i % len(frames)]} {message}")
                self.after(100, lambda: animate(i + 1))

        animate()

    def hide_loader(self):
        """Зупиняє анімацію"""
        self.is_loading = False
        self.lbl_stats.config(text="Готово")
        # Через 2 секунди прибираємо текст "Готово"
        self.after(2000, lambda: self.lbl_stats.config(text=""))

    def trigger_cloud_sync(self):
        self.show_loader("Синхронізація з хмарою...")

        # Використовуйте .after для того, щоб не заморозити UI під час мережевого запиту
        def sync_task():
            try:
                self.sync_mgr.sync()  # Ваша логіка
            finally:
                self.hide_loader()

        # Запускаємо в окремому потоці (якщо sync() блокує інтерфейс)
        import threading
        threading.Thread(target=sync_task, daemon=True).start()

    def interpolate_color(self, color1, color2, ratio):
        """Рахує проміжний колір між двома hex-кодами"""
        r1, g1, b1 = int(color1[1:3], 16), int(color1[3:5], 16), int(color1[5:7], 16)
        r2, g2, b2 = int(color2[1:3], 16), int(color2[3:5], 16), int(color2[5:7], 16)

        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        return f"#{r:02x}{g:02x}{b:02x}"

    def fade_theme(self, start_bg, end_bg, steps=10):
        """Плавно змінює фон редактора"""
        for i in range(steps + 1):
            ratio = i / steps
            color = self.interpolate_color(start_bg, end_bg, ratio)
            self.after(i * 25, lambda c=color: self.txt_content.config(bg=c))

    def show_loader(self, message="Синхронізація..."):
        """Проста анімація в статус-барі"""
        frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

        def animate(i=0):
            if getattr(self, 'is_loading', False):
                self.lbl_stats.config(text=f"{frames[i % len(frames)]} {message}")
                self.after(100, lambda: animate(i + 1))
            else:
                self.lbl_stats.config(text="Готово")

        self.is_loading = True
        animate()

    def hide_loader(self):
        self.is_loading = False

    def paste_image_from_clipboard(self, event=None):
        """Універсальний метод для вставки фото"""
        try:
            clipboard_text = self.clipboard_get().strip()

            # Якщо це посилання
            if clipboard_text.startswith("http"):
                self.insert_image_from_url(clipboard_text)
                return "break"  # Блокуємо стандартну дію, щоб посилання не вставилось текстом

        except Exception as e:
            print(f"Помилка вставки: {e}")

    def on_ctrl_m_action(self, event=None):
        print("Натиснуто Ctrl+M!")
        return "break"

    def register_widget(self, widget, key, is_button=True):
        """Реєструє віджет для майбутньої зміни мови та теми."""
        self.translatable_widgets.append({
            "widget": widget,
            "key": key,
            "is_button": is_button
        })

    def setup_ui(self):
        # Визначаємо початкову палітру для СВІТЛОЇ теми (стартовий стан програми)
        self.BG_SIDEBAR = "#FBFBFA"
        self.BG_EDITOR = "#FFFFFF"
        self.BG_INPUT = "#FFFFFF"
        self.TEXT_DARK = "#1A1A1A"
        self.TEXT_MUTED = "#555555"

        theme_name = "dark" if self.dark_mode else "light"
        c = theme.THEMES[theme_name]

        # --- БІЧНА ПАНЕЛЬ ---
        self.sidebar = tk.Frame(self, bd=0, width=260, bg=self.BG_SIDEBAR)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        self.lbl_logo = tk.Label(self.sidebar, text="Draftly",
                                 font=("Segoe UI", 14, "bold"),
                                 anchor="w",
                                 bg=self.BG_SIDEBAR,
                                 fg=self.TEXT_DARK)
        self.lbl_logo.pack(fill=tk.X, padx=15, pady=(20, 10))

        self.search_var = tk.StringVar()
        self.entry_search = tk.Entry(
            self.sidebar, textvariable=self.search_var, font=("Segoe UI", 10), bd=0,
            bg=self.BG_INPUT, fg=self.TEXT_DARK, insertbackground="black",
            highlightthickness=1, highlightbackground="#E0E0E0", highlightcolor="#2383E2"
        )
        self.entry_search.pack(fill=tk.X, padx=15, pady=(0, 15))
        self.search_var.trace_add("write", self.on_search_change)

        self.btn_add = tk.Button(self.sidebar, text="+ Нова головна сторінка", font=theme.FONT_SIDEBAR, bd=0,
                                 command=self.add_main_page, relief=tk.FLAT, anchor="w",
                                 bg=self.BG_SIDEBAR, fg=self.TEXT_DARK, activebackground="#E0E0E0", activeforeground=self.TEXT_DARK)
        self.btn_add.pack(fill=tk.X, padx=15, pady=3)
        self.register_widget(self.btn_add, "add_main")

        self.btn_add_sub = tk.Button(self.sidebar, text="➕ Додати підсторінку", font=("Segoe UI", 11), bd=0,
                                     command=self.add_sub_page, relief=tk.FLAT, anchor="w",
                                     bg=self.BG_SIDEBAR, fg=self.TEXT_DARK, activebackground="#E0E0E0",
                                     activeforeground=self.TEXT_DARK)
        self.btn_add_sub.pack(fill=tk.X, padx=15, pady=3)
        self.register_widget(self.btn_add_sub, "add_sub")

        # ПРОФЕСІЙНЕ ДЕРЕВО (Treeview)
        style = ttk.Style()
        style.theme_use("default")  # Використовуємо дефолтну тему для старту
        style.configure(
            "Treeview",
            background=self.BG_SIDEBAR,
            foreground=self.TEXT_DARK,
            fieldbackground=self.BG_SIDEBAR,
            bordercolor=self.BG_SIDEBAR,
            borderwidth=0,
            font=("Segoe UI", 10),
            rowheight=26
        )
        style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])  # Прибирає внутрішні рамки

        self.pages_tree = ttk.Treeview(self.sidebar, show="tree", selectmode="browse")
        self.pages_tree.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self.pages_tree.bind("<<TreeviewSelect>>", self.on_tree_page_select)
        self.pages_tree.bind("<Button-1>", self.on_tree_drag_start, add="+")
        self.pages_tree.bind("<B1-Motion>", self.on_tree_drag_motion, add="+")
        self.pages_tree.bind("<ButtonRelease-1>", self.on_tree_drag_drop, add="+")

        self.btn_delete = tk.Button(self.sidebar, text="🗑️ Видалити сторінку", font=theme.FONT_SIDEBAR, bd=0,
                                    command=self.delete_page, relief=tk.FLAT, anchor="w",
                                    bg=self.BG_SIDEBAR, fg=self.TEXT_DARK, activebackground="#E0E0E0", activeforeground=self.TEXT_DARK)
        self.btn_delete.pack(fill=tk.X, padx=15, pady=15)
        self.register_widget(self.btn_delete, "delete")

        # --- КНОПКА ДОВІДКИ В НИЗУ БІЧНОЇ ПАНЕЛІ ---
        self.btn_help_ui = tk.Button(
            self.sidebar, text="❓ Гарячі клавіші (Ctrl+H)", font=("Segoe UI", 10, "italic"), bd=0,
            command=self.show_hotkeys_help, relief=tk.FLAT, anchor="w",
            bg=self.BG_SIDEBAR, fg=self.TEXT_MUTED, activebackground=self.BG_SIDEBAR, activeforeground=self.TEXT_DARK, cursor="hand2"
        )
        self.btn_help_ui.pack(fill=tk.X, side=tk.BOTTOM, padx=15, pady=15)
        self.register_widget(self.btn_help_ui, "help")

        # --- ГОЛОВНА ОБЛАСТЬ ---
        self.main_area = tk.Frame(self, bg=self.BG_EDITOR)
        self.main_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=25, pady=(20, 10))

        # Тулбар
        self.toolbar = tk.Frame(self.main_area, bg=self.BG_EDITOR)
        self.toolbar.pack(fill=tk.X, pady=(0, 15))

        # Налаштування кнопок верхнього меню
        button_config = {
            "bg": "#F0F0F0", "fg": self.TEXT_DARK, "activebackground": "#E0E0E0",
            "activeforeground": self.TEXT_DARK, "relief": tk.FLAT, "font": ("Segoe UI", 9), "bd": 0, "pady": 3, "padx": 6
        }



        self._setup_toolbar()

        # --- ОБКЛАДИНКА (ВИПРАВЛЕНО ВИСОТУ ДО 260) ---
        self.cover_container = tk.Frame(self.main_area, height=260, bg=self.BG_EDITOR)
        self.cover_container.pack(fill=tk.X, expand=False, pady=(0, 15))
        self.cover_container.pack_propagate(False)

        self.cover_canvas = tk.Canvas(self.cover_container, bd=0, highlightthickness=0, bg=self.BG_EDITOR, height=260)
        self.cover_canvas.pack(fill=tk.BOTH, expand=True)

        self._cover_resize_timer = None
        app_ref = self

        def on_canvas_resize(event):
            if event.widget != app_ref.cover_canvas:
                return

            # Скасовуємо попередній таймер, якщо вікно активно розтягують
            if hasattr(app_ref, '_cover_resize_timer') and app_ref._cover_resize_timer:
                app_ref.after_cancel(app_ref._cover_resize_timer)

            def delayed_draw():
                if app_ref.current_page and app_ref.current_page in app_ref.pages:
                    app_ref.draw_cover(app_ref.pages[app_ref.current_page].get("cover"))

            # 50мс — ідеально для ресайзу вікна, але для зміни теми ми викликатимемо draw_cover НАПРЯМУ
            app_ref._cover_resize_timer = app_ref.after(50, delayed_draw)

        self.cover_canvas.bind("<Configure>", on_canvas_resize)

        # Оновлена кнопка зміни обкладинки
        self.btn_change_cover = tk.Button(
            self.cover_container, text="🖼️ Змінити обкладинку", font=("Segoe UI", 9, "bold"),
            bd=0, padx=10, pady=4, relief=tk.FLAT, command=self.open_cover_picker, cursor="hand2",
            bg="#FFFFFF", fg=self.TEXT_DARK, activebackground="#EAEAEA", activeforeground=self.TEXT_DARK,
            highlightthickness=1, highlightbackground="#D0D0D0"
        )
        self.btn_change_cover.place(relx=1.0, rely=1.0, x=-20, y=-20, anchor="se")
        self.register_widget(self.btn_change_cover, "change_cover")

        # --- ЗАГОЛОВОК ---
        self.title_frame = tk.Frame(self.main_area, bg=self.BG_EDITOR)
        self.title_frame.pack(fill=tk.X, pady=(10, 15))

        self.btn_page_icon = tk.Button(self.title_frame, text="📝", font=("Segoe UI", 24), bd=0, relief=tk.FLAT,
                                       command=self.open_emoji_picker, cursor="hand2", bg=self.BG_EDITOR, fg=self.TEXT_DARK,
                                       activebackground=self.BG_EDITOR)
        self.btn_page_icon.pack(side=tk.LEFT, padx=(0, 10))

        self.title_var = tk.StringVar()
        self.entry_title = tk.Entry(self.title_frame, textvariable=self.title_var, font=theme.FONT_TITLE, bd=0,
                                    bg=self.BG_EDITOR, fg=self.TEXT_DARK, insertbackground="black")
        self.entry_title.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=5)
        self.entry_title.bind("<KeyRelease>", self.rename_page)

        self.btn_add_cols = tk.Button(
            self.toolbar,
            text="⊞ Колонки",
            command=self.add_columns,  # Викликає метод, який ми написали раніше
            bg=c["bg_button"],
            fg=c["text_main"],
            relief="flat",
            bd=0,
            padx=10
        )
        self.btn_add_cols.pack(side=tk.LEFT, padx=5)

        # Реєструємо кнопку для оновлення теми
        self.register_widget(self.btn_add_cols, "btn_cols", is_button=True)

        # --- РЕДАКТОР ---
        self.txt_content = tk.Text(
            self.main_area, font=theme.FONT_BODY, bd=0, wrap=tk.WORD, highlightthickness=0,
            undo=True, autoseparators=True, padx=15, pady=10,
            bg=self.BG_EDITOR, fg=self.TEXT_DARK, insertbackground="black"
        )
        self.txt_content.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        self.txt_content.tag_configure("link", foreground="#2383E2", underline=True)
        self.txt_content.tag_bind("link", "<Button-1>", self.on_link_click)
        self.txt_content.tag_bind("link", "<Enter>", lambda e: self.txt_content.config(cursor="hand2"))
        self.txt_content.tag_bind("link", "<Leave>", lambda e: self.txt_content.config(cursor="xterm"))

        self.txt_content.bind("<Control-i>", self.paste_image_from_clipboard)
        self.txt_content.bind("<Control-I>", self.paste_image_from_clipboard)
        self.txt_content.bind("<Control-period>", self.paste_image_from_clipboard)

        self.txt_content.bind("<Control-m>", self.on_ctrl_m_action)
        self.txt_content.bind("<Control-M>", self.on_ctrl_m_action)

        f_family = theme.FONT_BODY[0]
        f_size = theme.FONT_BODY[1]

        editor_ui.setup_editor_tags(self.txt_content, self)

        # --- СТАТУС-БАР ---
        self.status_bar = tk.Frame(self.main_area, height=25, bg=self.BG_EDITOR)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM, pady=(5, 0))

        self.lbl_stats = tk.Label(self.status_bar, text="", font=("Segoe UI", 9), anchor="w", bg=self.BG_EDITOR,
                                  fg=self.TEXT_MUTED)
        self.lbl_stats.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.lbl_todo_stats = tk.Label(self.status_bar, text="", font=("Segoe UI", 9, "bold"), anchor="e", bg=self.BG_EDITOR,
                                       fg=self.TEXT_MUTED)
        self.lbl_todo_stats.pack(side=tk.RIGHT)

        # У методі setup_ui, десь біля self.sidebar
        self.lang_frame = tk.Frame(self.sidebar, bg=self.BG_SIDEBAR)
        self.lang_frame.pack(side=tk.BOTTOM, pady=10)

        self.lang_frame = tk.Frame(self.sidebar, bg=c["bg_sidebar"])  # c["bg_sidebar"] береться з вашого методу
        self.lang_frame.pack(side=tk.BOTTOM, pady=10)

        # Зберігаємо їх як self.btn_lang_ua та self.btn_lang_en
        self.btn_lang_ua = tk.Button(self.lang_frame, text="UA", command=lambda: self.change_language("uk"))
        self.btn_lang_ua.pack(side=tk.LEFT, padx=5)

        self.btn_lang_en = tk.Button(self.lang_frame, text="EN", command=lambda: self.change_language("en"))
        self.btn_lang_en.pack(side=tk.LEFT, padx=5)

        # --- КОНТЕКСТНЕ МЕНЮ ДЛЯ РЕДАКТОРA ---
        self.editor_context_menu = tk.Menu(self, tearoff=0, bg="#2A2A2A", fg="#FFFFFF", activebackground="#2383E2",
                                           activeforeground="#FFFFFF", bd=0)

        self.editor_context_menu.add_command(label="✂️ Вирізати",
                                             command=lambda: [self.txt_content.event_generate("<<Cut>>"),
                                                              self.on_key_release(None)])
        self.editor_context_menu.add_command(label="📋 Копіювати",
                                             command=lambda: self.txt_content.event_generate("<<Copy>>"))
        self.editor_context_menu.add_command(label="📥 Вставити",
                                             command=lambda: [self.txt_content.event_generate("<<Paste>>"),
                                                              self.check_markdown(None), self.on_key_release(None)])
        self.editor_context_menu.add_separator()

        self.editor_context_menu.add_command(label="✨ Покращити стиль",
                                             command=lambda: self.run_ai_action("improve"))
        self.editor_context_menu.add_command(label="✂️ Скоротити",
                                             command=lambda: self.run_ai_action("shorten"))
        self.editor_context_menu.add_command(label="✅ Виправити помилки",
                                             command=lambda: self.run_ai_action("fix"))
        self.editor_context_menu.add_separator()

        self.editor_context_menu.add_command(label="Format: 🍅 Жирний",
                                             command=lambda: app_ref.apply_text_tag_via_menu("bold"))
        self.editor_context_menu.add_command(label="Format: 🌾 Курсив",
                                             command=lambda: app_ref.apply_text_tag_via_menu("italic"))
        self.editor_context_menu.add_command(label="Format: 🎨 Колір",
                                             command=lambda: [self.change_text_color(), self.on_key_release(None)])
        self.editor_context_menu.add_separator()

        self.editor_context_menu.add_command(label="Heading 1", command=lambda: app_ref.insert_markdown_via_menu("# "))
        self.editor_context_menu.add_command(label="Heading 2", command=lambda: app_ref.insert_markdown_via_menu("## "))
        self.editor_context_menu.add_command(label="Heading 3",
                                             command=lambda: app_ref.insert_markdown_via_menu("### "))
        self.editor_context_menu.add_separator()

        self.editor_context_menu.add_command(label="✨ Очистити весь документ",
                                             command=lambda: [self.txt_content.delete("1.0", tk.END),
                                                              self.on_key_release(None)])

        self.txt_content.bind("<Button-3>", app_ref.show_editor_context_menu)

        self.apply_theme()
        self.update_sidebar_list()

    def translate_all(self):
        """Оновлює ВЕСЬ інтерфейс за поточною мовою."""
        texts = self.lang_data[self.lang]

        # 1. Оновлюємо кнопки та лейбли
        for item in self.translatable_widgets:
            widget, key = item["widget"], item["key"]
            if key in texts:
                widget.config(text=texts[key])

        # 2. Оновлюємо тулбар
        for key, btn in self.toolbar_buttons.items():
            if key in texts:
                btn.config(text=texts[key])

        # 3. Оновлюємо складні компоненти
        self.update_context_menu(texts)
        self.update_calendar_lang(texts)
        self.update_kanban_lang(texts)

    def update_calendar_lang(self, texts):
        # Якщо CalendarWindow має свій метод оновлення
        if hasattr(self, 'calendar_window') and self.calendar_window:
            self.calendar_window.title(texts.get("calendar_title", "Календар"))

    def update_kanban_lang(self, texts):
        # Оновлення заголовків дошки
        if hasattr(self, 'kanban_board'):
            self.kanban_board.update_labels(
                todo=texts.get("kanban_todo", "Зробити"),
                done=texts.get("kanban_done", "Виконано")
            )

    def update_context_menu(self, texts):
        """Оновлює контекстне меню за індексами."""
        # 0, 1, 2 - команди редагування
        self.editor_context_menu.entryconfigure(0, label="✂️ " + texts.get("menu_cut", "Вирізати"))
        self.editor_context_menu.entryconfigure(1, label="📋 " + texts.get("menu_copy", "Копіювати"))
        self.editor_context_menu.entryconfigure(2, label="📥 " + texts.get("menu_paste", "Вставити"))

        # 3 - separator (його не чіпаємо)

        # 4, 5, 6 - AI команди
        self.editor_context_menu.entryconfigure(4, label="✨ " + texts.get("ai_improve", "Покращити стиль"))
        self.editor_context_menu.entryconfigure(5, label="✂️ " + texts.get("ai_shorten", "Скоротити"))
        self.editor_context_menu.entryconfigure(6, label="✅ " + texts.get("ai_fix", "Виправити помилки"))

        # 8, 9, 10 - Форматування
        self.editor_context_menu.entryconfigure(8, label="Format: 🍅 " + texts.get("fmt_bold", "Жирний"))
        self.editor_context_menu.entryconfigure(9, label="Format: 🌾 " + texts.get("fmt_italic", "Курсив"))
        self.editor_context_menu.entryconfigure(10, label="Format: 🎨 " + texts.get("fmt_color", "Колір"))

        # 11 - separator

        # 12, 13, 14 - Заголовки
        self.editor_context_menu.entryconfigure(12, label=texts.get("h1", "Heading 1"))
        self.editor_context_menu.entryconfigure(13, label=texts.get("h2", "Heading 2"))
        self.editor_context_menu.entryconfigure(14, label=texts.get("h3", "Heading 3"))

        # 15 - separator

        # 16 - Очищення
        self.editor_context_menu.entryconfigure(16, label="✨ " + texts.get("clear_doc", "Очистити весь документ"))

    def change_language(self, lang_code):
        self.lang = lang_code
        texts = self.lang_data[self.lang]

        # Оновлюємо всі зареєстровані кнопки
        for item in self.translatable_widgets:
            if item["key"] in texts:
                item["widget"].config(text=texts[item["key"]])

        # Оновлюємо тулбар (якщо у вас є словник self.toolbar_buttons)
        for key, btn in self.toolbar_buttons.items():
            if key in texts:
                btn.config(text=texts[key])


        # Оновлюємо логотип
        self.lbl_logo.config(text=texts["title"])
        self.update_context_menu(texts)

    # --- ПАНЕЛЬ AI ---

    def _setup_ai_panel(self):
        # Кольори
        BG_PANEL = "#F7F7F7"
        BG_CHAT = "#FFFFFF"
        BG_INPUT = "#FFFFFF"
        BORDER = "#E0E0E0"
        TEXT = "#1A1A1A"

        self.ai_panel = tk.Frame(self, bg=BG_PANEL, width=260, height=450,
                                 highlightbackground=BORDER, highlightthickness=1)
        self.ai_panel.pack_propagate(False)

        # 1. Хедер
        header = tk.Frame(self.ai_panel, bg=BG_PANEL, height=35)
        header.pack(side=tk.TOP, fill=tk.X)

        tk.Label(header, text="🤖 Draftly AI", bg=BG_PANEL, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=10)

        tk.Button(header, text="✕", command=self.toggle_ai_panel, bg=BG_PANEL,
                  bd=0, fg="#555555", activebackground="#DDDDDD").pack(side=tk.RIGHT, padx=5)

        header.bind("<ButtonPress-1>", self.start_move)
        header.bind("<B1-Motion>", self.do_move)

        # 2. Поле вводу (знизу)
        input_frame = tk.Frame(self.ai_panel, bg=BG_PANEL, bd=0)
        input_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)

        self.ai_input = tk.Entry(input_frame, font=("Segoe UI", 10), bg=BG_INPUT,
                                 fg=TEXT, bd=0, insertbackground="black",
                                 highlightthickness=1, highlightbackground=BORDER)
        self.ai_input.pack(fill=tk.X, ipady=3, padx=2, pady=2)
        self.ai_input.bind("<Return>", self.send_to_ai)

        # 3. Чат (заповнює все між хедером і вводом)
        from tkinter.scrolledtext import ScrolledText
        self.ai_output = ScrolledText(self.ai_panel, bg=BG_CHAT, fg=TEXT,
                                      font=("Segoe UI", 9), bd=0, padx=10, pady=10,
                                      highlightthickness=1, highlightbackground=BORDER)
        self.ai_output.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.ai_output.config(state=tk.DISABLED)

    def run_ai_action(self, action_type):
        try:
            # Перевірка на виділення тексту
            self.txt_content.tag_ranges(tk.SEL)

            start = self.txt_content.index(tk.SEL_FIRST)
            end = self.txt_content.index(tk.SEL_LAST)
            selected_text = self.txt_content.get(start, end)

            if not selected_text.strip():
                messagebox.showinfo("Інфо", "Виділений текст порожній.")
                return

            self.set_ai_status("AI аналізує...")
            self.update()

            prompts = {
                "improve": "Покращ стиль цього тексту. Віддай виключно відредагований текст, не додавай жодних вступних фраз чи пояснень:",
                "shorten": "Скороти цей текст, залиш тільки головну думку. Віддай виключно результат, без жодних коментарів:",
                "fix": "Виправ граматичні та пунктуаційні помилки. Поверни лише виправлений текст, не додавай жодних вступних слів:"
            }
            query = f"{prompts.get(action_type, '')}\n\n{selected_text}\n\n(Відповідай тільки самим текстом, без жодних зайвих слів!)"

            # Виклик вашого AI
            response = self.ai.ask_ai(f"{prompts.get(action_type, '')}\n\n{selected_text}")

            # Якщо AI повернув None або помилку
            if not response:
                self.set_ai_status("Помилка AI")
                messagebox.showerror("Помилка", "AI не повернув відповідь.")
                return

            # Вставка результату
            self.txt_content.delete(start, end)
            self.txt_content.insert(start, response)

            self.set_ai_status("Готовий до роботи")

        except tk.TclError:
            messagebox.showwarning("Увага", "Будь ласка, спочатку виділіть текст мишкою!")
            self.set_ai_status("Готовий")
        except Exception as e:
            self.set_ai_status("Помилка")
            messagebox.showerror("Критична помилка", f"Щось пішло не так: {str(e)}")

    def update_ai_panel_theme(self):
        # Визначаємо палітри
        is_dark = getattr(self, 'dark_mode', False)

        bg_panel = "#1E1E1E" if is_dark else "#F7F7F7"
        bg_chat = "#191919" if is_dark else "#FFFFFF"
        bg_input = "#252525" if is_dark else "#FFFFFF"
        text_color = "#D4D4D4" if is_dark else "#1A1A1A"
        border = "#333333" if is_dark else "#E0E0E0"
        cursor = "white" if is_dark else "black"

        # Оновлюємо елементи панелі
        if hasattr(self, 'ai_panel'):
            self.ai_panel.config(bg=bg_panel, highlightbackground=border)
            # Оновлюємо область чату
            self.ai_output.config(bg=bg_chat, fg=text_color)
            # Оновлюємо поле вводу
            self.ai_input.config(bg=bg_input, fg=text_color, insertbackground=cursor,
                                 highlightbackground=border)
            # Оновлюємо хедер (якщо він є окремим фреймом)
            for widget in self.ai_panel.winfo_children():
                if isinstance(widget, tk.Frame):  # Оновлюємо всі внутрішні фрейми
                    widget.config(bg=bg_panel)

    def set_ai_status(self, message):
        if hasattr(self, 'lbl_stats'):
            self.lbl_stats.config(text=message)
            self.update_idletasks()

    def toggle_ai_panel(self):
        if not hasattr(self, 'ai_panel'):
            self._setup_ai_panel()

        if self.ai_panel.winfo_ismapped():
            self.ai_panel.place_forget()
        else:
            # Ставимо панель з відступом
            self.ai_panel.place(x=750, y=100, width=260, height=450)
            self.ai_panel.lift()
            # Автоматично ставимо фокус в поле вводу
            self.ai_input.focus_set()

    def add_message(self, text, is_user=True):
        self.ai_output.config(state=tk.NORMAL)
        prefix = "Ви: " if is_user else "AI: "
        self.ai_output.insert(tk.END, f"{prefix}{text}\n\n")
        self.ai_output.see(tk.END)
        self.ai_output.config(state=tk.DISABLED)

    def send_to_ai(self, event=None):
        query = self.ai_input.get().strip()
        if not query: return
        self.add_message(query, is_user=True)
        self.ai_input.delete(0, tk.END)

        # Виклик AI
        if hasattr(self, 'ai'):
            response = self.ai.ask_ai(query)
            self.add_message(response, is_user=False)

    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        x = self.ai_panel.winfo_x() + (event.x - self.x)
        y = self.ai_panel.winfo_y() + (event.y - self.y)
        self.ai_panel.place(x=x, y=y)

    def _setup_toolbar(self):
        self.toolbar = tk.Frame(self.main_area, bg=self.BG_EDITOR)
        self.toolbar.pack(fill=tk.X, pady=(0, 15))

        button_config = {
            "bg": "#F0F0F0", "fg": self.TEXT_DARK, "activebackground": "#E0E0E0",
            "activeforeground": self.TEXT_DARK, "relief": tk.FLAT, "font": ("Segoe UI", 9),
            "bd": 0, "pady": 3, "padx": 6
        }

        # Словник для зберігання кнопок
        self.toolbar_buttons = {}

        # Список кнопок: (ключ_для_мови, текст_за_замовчуванням, команда, сторона)
        buttons = [
            ("btn_color", "🎨 Колір", self.change_text_color, tk.LEFT),
            ("btn_deadline", "📅 Дедлайн", self.open_calendar, tk.LEFT),
            ("btn_favorite", "☆ Обране", self.toggle_favorite, tk.LEFT),
            ("btn_theme", "🌙 Тема", self.toggle_theme, tk.LEFT),
            ("btn_ai", "🤖 AI", self.toggle_ai_panel, tk.LEFT),
            ("btn_zen", "🎯 Zen", self.toggle_zen_mode, tk.LEFT),
            ("btn_export", "📤 Експорт", self.export_to_html, tk.LEFT),
            ("btn_board", "📊 Дошка", self.insert_kanban_board, tk.LEFT),
            ("btn_list", "📝 Список", self.insert_db_list, tk.LEFT),
            ("btn_backup", "💾 Бекап", self.sync_mgr.create_local_backup, tk.RIGHT),
            ("btn_sync", "☁️ Синхронізація", self.trigger_cloud_sync, tk.RIGHT),
        ]

        for key, text, cmd, side in buttons:
            btn = ui_utils.create_toolbar_btn(self.toolbar, text, cmd, button_config)
            self.toolbar_buttons[key] = btn  # Зберігаємо у словник

            padx = (0, 4) if side == tk.LEFT else (4, 0)
            btn.pack(side=side, padx=padx)

    def apply_text_tag_via_menu(self, tag_name):
        """Застосовує або знімає тег (жирний/курсив) для виділеного тексту через ПКМ"""
        try:
            # Перевіряємо, чи є виділений текст
            if self.txt_content.tag_ranges("sel"):
                start = self.txt_content.index("sel.first")
                end = self.txt_content.index("sel.last")

                # Перевіряємо, чи цей тег уже накладено на перший символ виділення
                current_tags = self.txt_content.tag_names(start)

                if tag_name in current_tags:
                    # Якщо тег є — знімаємо його
                    self.txt_content.tag_remove(tag_name, start, end)
                else:
                    # Якщо тегу немає — накладаємо
                    self.txt_content.tag_add(tag_name, start, end)

                # Примусово повертаємо фокус у текстове поле
                self.txt_content.focus_set()

                # Оновлюємо збереження/статистику
                if hasattr(self, "on_key_release"):
                    self.on_key_release(None)
        except tk.TclError:
            # Якщо нічого не виділено, просто ігноруємо, щоб програма не падала
            pass

    def insert_markdown_via_menu(self, markdown_symbol):
        """Безпечно вставляє символ Markdown на початок рядка."""
        # Використовуємо '1.0' для безпечної роботи з індексами
        current_line = self.txt_content.index(tk.INSERT).split('.')[0]
        start_of_line = f"{current_line}.0"

        # 1. Вставляємо символ
        self.txt_content.insert(start_of_line, markdown_symbol)

        # 2. Оновлюємо курсор, щоб він був відразу після вставленого символу
        # (якщо ми вставили '# ', курсор має стати на 3-ю позицію)
        new_cursor_pos = f"{current_line}.{len(markdown_symbol)}"
        self.txt_content.mark_set(tk.INSERT, new_cursor_pos)

        # 3. Викликаємо перевірку без фейкової події, якщо це можливо
        if hasattr(self, "check_markdown"):
            self.check_markdown(None)

            # 4. Оновлюємо статус, але НЕ викликаємо on_key_release,
        # бо check_markdown вже зробив основну роботу
        self.update_status_bar()
        self.auto_save()

    def show_editor_context_menu(self, event):
        """Показує покращене контекстне меню для тексту"""
        bg_color = "#2A2A2A" if self.dark_mode else "#FFFFFF"
        fg_color = "#FFFFFF" if self.dark_mode else "#1A1A1A"
        self.editor_context_menu.config(bg=bg_color, fg=fg_color)
        self.editor_context_menu.tk_popup(event.x_root, event.y_root)

    def show_tree_context_menu(self, event):
        """Показує контекстне меню для дерева сторінок з автовиділенням елемента"""
        clicked_item = self.pages_tree.identify_row(event.y)
        if clicked_item:
            # Виділяємо елемент, на який навели мишку
            self.pages_tree.selection_set(clicked_item)

            # Завантажуємо контент цієї сторінки в редактор (якщо метод існує)
            if hasattr(self, "on_tree_page_select"):
                self.on_tree_page_select(None)

            bg_color = "#2A2A2A" if self.dark_mode else "#FFFFFF"
            fg_color = "#FFFFFF" if self.dark_mode else "#1A1A1A"
            self.tree_context_menu.config(bg=bg_color, fg=fg_color)
            self.tree_context_menu.tk_popup(event.x_root, event.y_root)

    def update_sidebar_list(self, search_query=None):
        """
        Оновлює бічну панель: очищає дерево, сортує (обране зверху) та заповнює даними.
        """
        # 1. Повне очищення дерева
        self.pages_tree.delete(*self.pages_tree.get_children())

        # 2. Перевірка наявності даних
        if not hasattr(self, "pages") or not self.pages:
            return

        # 3. Підготовка пошукового запиту
        query = search_query.strip().lower() if search_query and search_query.strip() else None

        # 4. Сортування сторінок: Обрані (is_favorite=True) йдуть першими
        # Сортуємо за ключем is_favorite (True > False), тому reverse=True
        sorted_items = sorted(self.pages.items(),
                              key=lambda item: item[1].get("is_favorite", False),
                              reverse=True)

        inserted_items = {}

        # Допоміжна функція для тексту
        def get_display_text(page_data, page_id):
            title = page_data.get("title", page_id)
            icon = page_data.get("icon", "📝")
            is_fav = page_data.get("is_favorite", False)
            prefix = "⭐ " if is_fav else ""
            return f"{prefix}{icon} {title}"

        # 5. Перший прохід: Додаємо ГОЛОВНІ сторінки
        for page_id, page_data in sorted_items:
            if not page_data.get("parent"):
                title = page_data.get("title", "").lower()
                if query and query not in title:
                    continue

                display_text = get_display_text(page_data, page_id)
                # Вставка елемента
                if not self.pages_tree.exists(page_id):
                    item = self.pages_tree.insert("", "end", iid=page_id, text=display_text)
                    inserted_items[page_id] = item

        # 6. Другий прохід: Додаємо ПІДСТОРІНКИ
        for page_id, page_data in sorted_items:
            parent = page_id  # Тимчасова змінна для зрозумілості
            # Перевіряємо сторінки, у яких є батько
            parent_id = page_data.get("parent")
            if parent_id and parent_id in inserted_items:
                title = page_data.get("title", "").lower()
                if query and query not in title:
                    continue

                display_text = get_display_text(page_data, page_id)
                if not self.pages_tree.exists(page_id):
                    item = self.pages_tree.insert(parent_id, "end", iid=page_id, text=display_text)
                    inserted_items[page_id] = item

    def on_tree_page_select(self, event):
        # 1. ЗБЕРЕЖЕННЯ ПОТОЧНОГО СТАНУ ПЕРЕД ПЕРЕМИКАННЯМ
        if self.current_page:
            self.auto_save()

        # 2. Отримуємо ID вибраного елемента
        selected_items = self.pages_tree.selection()
        if not selected_items:
            return

        page_id = selected_items[0]
        self.current_page = page_id

        if page_id in self.pages:
            page_data = self.pages[page_id]

            # 3. Оновлення інтерфейсу (заголовок та іконка)
            self.title_var.set(page_data.get("title", "Без назви"))
            self.btn_page_icon.config(text=page_data.get("icon", "📝"))

            # 4. Очищення редактора
            self.txt_content.delete("1.0", tk.END)

            # 5. Відновлення тексту ТА тегів із дампа
            if "dump" in page_data:
                active_tags = {}
                for key, value, index in page_data["dump"]:
                    if key == "text":
                        self.txt_content.insert(index, value)
                    elif key == "tagon":
                        active_tags[value] = index
                    elif key == "tagoff":
                        if value in active_tags:
                            start_index = active_tags[value]
                            self.txt_content.tag_add(value, start_index, index)
                            del active_tags[value]
            else:
                # Якщо дампа немає (стара сторінка), просто вставляємо текст
                self.txt_content.insert("1.0", page_data.get("content", ""))

            # 6. ПРИМУСОВА АКТИВАЦІЯ ПОСИЛАНЬ
            # Це критично важливо, щоб після завантаження [[Wiki-посилання]] стали активними
            self.scan_for_links()

            # 7. Оновлення статистики (якщо у вас є цей метод)
            self.update_status_bar()

    # --- ОНОВЛЕНА ЛОГІКА DRAG & DROP ДЛЯ TREEVIEW ---
    def on_tree_drag_start(self, event):
        """Спрацьовує при натисканні на елемент для початку перетягування."""
        item = self.pages_tree.identify_row(event.y)
        # Дозволяємо перетягувати тільки конкретні сторінки (ігноруємо кореневі папки)
        if item and item in self.pages:
            self.dragged_item_id = item
            self.pages_tree.configure(cursor="hand2")

    def on_tree_drag_motion(self, event):
        """Спрацьовує під час руху миші з затиснутою кнопкою."""
        if not self.dragged_item_id:
            return

        # Визначаємо, над яким елементом зараз перебуває курсор
        target_item = self.pages_tree.identify_row(event.y)

        # Візуальне підсвічування: виділяємо елемент під мишкою
        if target_item:
            self.pages_tree.selection_set(target_item)
        else:
            self.pages_tree.selection_remove(self.pages_tree.selection())

    def toggle_strikethrough(self, event=None):
        try:
            # Перевіряємо, чи є виділений текст
            start = self.txt_content.index("sel.first")
            end = self.txt_content.index("sel.last")

            # Перевіряємо, чи вже накладено тег закреслення
            current_tags = self.txt_content.tag_names(start)
            if "strike" in current_tags:
                self.txt_content.tag_remove("strike", start, end)
            else:
                self.txt_content.tag_add("strike", start, end)
        except tk.TclError:
            # Якщо нічого не виділено, просто ігноруємо
            pass
        return "break"

    def on_tree_drag_drop(self, event):
        """Спрацьовує, коли користувач відпускає кнопку миші."""
        self.pages_tree.configure(cursor="")
        if not self.dragged_item_id:
            return

        # Точно визначаємо фінальну ціль скидання
        target = self.pages_tree.identify_row(event.y)

        # Очищаємо тимчасове виділення миші
        self.pages_tree.selection_remove(self.pages_tree.selection())

        # Якщо скинули на той самий елемент або в порожнечу — нічого не робимо
        if target == self.dragged_item_id:
            self.dragged_item_id = None
            self.load_page_content(self.current_page)  # повертаємо фокус на поточну сторінку
            return

        # Якщо скинули на базові папки або повз дерево — сторінка стає Головною (parent = None)
        if target in ["", "📂 УСІ СТОРІНКИ", "📂 УСІ СТОРІНКИ".lower()]:
            self.pages[self.dragged_item_id]["parent"] = None
        elif target.startswith("fav_"):
            # Якщо випадково скинули на копію в "Обраному", знаходимо оригінал
            actual_target = target.replace("fav_", "")
            if actual_target in self.pages and actual_target != self.dragged_item_id:
                if not self.is_descendant(self.dragged_item_id, actual_target):
                    self.pages[self.dragged_item_id]["parent"] = actual_target
        elif target in self.pages:
            # Перевірка на циклічну вкладеність (не можна кинути батька в сина)
            if self.is_descendant(self.dragged_item_id, target):
                messagebox.showwarning("Помилка ієрархії",
                                       "Неможливо перемістити сторінку всередину власної підсторінки!")
                self.dragged_item_id = None
                self.load_page_content(self.current_page)
                return

            # Змінюємо батька сторінки на нову ціль
            self.pages[self.dragged_item_id]["parent"] = target

        # Зберігаємо оновлену структуру в JSON
        data_manager.save_pages(self.pages)

        # Перемальовуємо дерево з урахуванням нових зв'язків parent-child
        self.update_sidebar_list(self.search_var.get().strip().lower())

        # Активуємо сторінку, яку щойно перетягнули
        self.load_page_content(self.dragged_item_id)
        self.dragged_item_id = None

    def is_descendant(self, parent, child):
        """
        Перевіряє, чи є сторінка child підсторінкою для parent.
        Захищає Drag & Drop від створення циклічних залежностей.
        """
        current = child
        while current is not None:
            current_parent = self.pages.get(current, {}).get("parent")
            if current_parent == parent:
                return True
            current = current_parent
        return False

    def toggle_tag(self, tag_name):
        print(f"DEBUG: Намагаюся застосувати тег: {tag_name}")  # Ви побачите це в консолі
        try:
            # Перевіряємо, чи є виділений текст
            ranges = self.txt_content.tag_ranges("sel")
            if not ranges:
                print("DEBUG: Текст не виділено")
                return "break"

            start = self.txt_content.index("sel.first")
            end = self.txt_content.index("sel.last")
            current_tags = self.txt_content.tag_names(start)

            if tag_name in current_tags:
                self.txt_content.tag_remove(tag_name, start, end)
                print(f"DEBUG: Тег {tag_name} видалено")
            else:
                self.txt_content.tag_add(tag_name, start, end)
                print(f"DEBUG: Тег {tag_name} додано")

            self.auto_save()
            return "break"
        except Exception as e:
            print(f"DEBUG: Помилка: {e}")

    # --- СТВОРЕННЯ, ВИДАЛЕННЯ ТА ПЕРЕЙМЕНУВАННЯ СТОРІНОК ---
    def sync_current_text(self):
        """Зберігає текст з поля у словник сторінок, якщо є активна сторінка"""
        print(f"Збережено: {self.txt_content.get('1.0', 'end-1c')[:10]}...")
        if self.current_page and self.current_page in self.pages:
            # Отримуємо текст з віджета
            text = self.txt_content.get("1.0", "end-1c")
            # Зберігаємо у словник
            self.pages[self.current_page]["content"] = text
            # Можна відразу оновити файл, щоб дані не втратились при вильоті
            data_manager.save_pages(self.pages)

    def add_main_page(self):
        self.sync_current_text()
        name = simpledialog.askstring("Нова сторінка", "Введіть назву головної сторінки:")
        if name:
            if name in self.pages:
                messagebox.showwarning("Помилка", "Сторінка з такою назвою вже існує!")
                return
            self.pages[name] = {"blocks": [{"text": "", "tags": []}], "parent": None, "icon": "📝",
                                "cover": theme.DEFAULT_COVER, "is_favorite": False}
            data_manager.save_pages(self.pages)
            self.update_sidebar_list()
            self.load_page_content(name)

    def add_sub_page(self):
        self.sync_current_text()
        if not self.current_page:
            return
        name = simpledialog.askstring("Нова підсторінка", f"Введіть назву підсторінки для '{self.current_page}':")
        if name:
            if name in self.pages:
                messagebox.showwarning("Помилка", "Сторінка з такою назвою вже існує!")
                return
            self.pages[name] = {"blocks": [{"text": "", "tags": []}], "parent": self.current_page, "icon": "📄",
                                "cover": theme.DEFAULT_COVER, "is_favorite": False}
            data_manager.save_pages(self.pages)
            self.update_sidebar_list()
            self.load_page_content(name)

    def delete_page(self):
        self.sync_current_text()
        if not self.current_page:
            return
        if len(self.pages) <= 1:
            messagebox.showwarning("Помилка", "Неможливо видалити останню сторінку у вашому просторі!")
            return
        if messagebox.askyesno("Видалення",
                               f"Ви впевнені, що хочете видалити сторінку '{self.current_page}' та її підсторінки?"):
            to_delete = [self.current_page]

            # Також шукаємо всі дочірні підсторінки
            def collect_children(p_name):
                for name, info in self.pages.items():
                    if info.get("parent") == p_name:
                        to_delete.append(name)
                        collect_children(name)

            collect_children(self.current_page)
            for p in to_delete:
                if p in self.pages:
                    self.pages.pop(p)

            data_manager.save_pages(self.pages)
            self.current_page = list(self.pages.keys())[0]
            self.update_sidebar_list()
            self.load_page_content(self.current_page)

    def rename_page(self, event=None):
        self.sync_current_text()
        new_name = self.title_var.get().strip()
        if not new_name or new_name == self.current_page or new_name in self.pages:
            return

        # 1. СИНХРОНІЗАЦІЯ: Зберігаємо поточний текст з віджета в словник ПЕРЕД перейменуванням
        self.pages[self.current_page]["content"] = self.txt_content.get("1.0", "end-1c")

        # 2. Перейменування в словнику
        self.pages[new_name] = self.pages.pop(self.current_page)

        # Оновлення батьківських зв'язків
        for name, info in self.pages.items():
            if info.get("parent") == self.current_page:
                info["parent"] = new_name

        self.current_page = new_name

        # 3. Зберігаємо дані в файл (це важливо!)
        data_manager.save_pages(self.pages)

        # 4. Оновлюємо інтерфейс
        self.update_sidebar_list(self.search_var.get().strip().lower())

        # ОНОВЛЕННЯ AI:
        # Використовуємо ключ сторінки як ID, і контент, який зараз у редакторі
        content = self.txt_content.get("1.0", tk.END).strip()
        self.ai.add_or_update_note(self.current_page, content)

    # --- КЕРУВАННЯ ТЕКСТОМ ТА ОБКЛАДИНКАМИ ---
    def open_cover_picker(self):
        """Відкриває сучасне вікно вибору обкладинок з можливістю додавання через URL та створення градієнтів"""
        import tkinter as tk

        # Спробуємо імпортувати словник обкладинок з файлу тем
        try:
            import theme
            COVERS_SOURCE = theme.COVERS
        except ImportError:
            # Резервний варіант, якщо модуль не знайдено
            COVERS_SOURCE = {
                "color_soft_grey": {"type": "color", "value": "#E0E0E0", "text": "Ніжно-Сірий"},
                "color_soft_blue": {"type": "color", "value": "#E3F2FD", "text": "Пастельний Синій"},
                "color_soft_green": {"type": "color", "value": "#E8F5E9", "text": "Мускусний Зелений"},
                "gradient_sunset": {"type": "gradient", "colors": ["#f12711", "#f5af19"],
                                    "text": "Захід Сонця (Градієнт)"},
                "gradient_ocean": {"type": "gradient", "colors": ["#11998e", "#38ef7d"], "text": "Океан (Gradієнт)"},
                "gradient_space": {"type": "gradient", "colors": ["#0F2027", "#203A43"],
                                   "text": "Космічний (Градієнт)"},
            }

        # ЗАЛІЗОБЕТОННЕ ЗБЕРЕЖЕННЯ КОНТЕКСТУ ДОДАТКА
        app = self

        picker_window = tk.Toplevel(app)
        picker_window.title("Вибір обкладинки")
        picker_window.geometry("390x580")  # Комфортна висота для списку та трьох кнопок
        picker_window.resizable(False, False)

        # Визначення теми та кольорової палітри
        is_dark = getattr(app, 'dark_mode', False)
        if is_dark:
            bg_main = "#191919"
            bg_card = "#222222"
            fg_text = "#FFFFFF"
            active_bg = "#2C2C2C"
            border_color = "#2A2A2A"
            icon_delete = "#E74C3C"

            # Пастельні фони для кнопок у темній темі
            bg_btn_grad = "#1A3322";
            fg_btn_grad = "#2ECC71"
            bg_btn_url = "#332418";
            fg_btn_url = "#E67E22"
            bg_btn_file = "#132533";
            fg_btn_file = "#3498DB"
        else:
            bg_main = "#FFFFFF"
            bg_card = "#F7F7F7"
            fg_text = "#191919"
            active_bg = "#EFEFEF"
            border_color = "#EAEAEA"
            icon_delete = "#E74C3C"

            # Легкі пастельні фони для кнопок у світлій темі (як на скріншоті 3)
            bg_btn_grad = "#EBF7EE";
            fg_btn_grad = "#27AE60"
            bg_btn_url = "#FEF5E7";
            fg_btn_url = "#D35400"
            bg_btn_file = "#EBF3FA";
            fg_btn_file = "#1A62B0"

        picker_window.configure(bg=bg_main)

        # Upper Panel (Заголовок + Акуратна кнопка видалення)
        header_frame = tk.Frame(picker_window, bg=bg_main)
        header_frame.pack(fill="x", padx=20, pady=(20, 10))

        lbl_title = tk.Label(header_frame, text="✨ Виберіть обкладинку", font=("Segoe UI", 12, "bold"), bg=bg_main,
                             fg=fg_text)
        lbl_title.pack(side="left")

        # Внутрішня функція обробки вибору та закриття вікна
        def select_and_close(cover_key, action_type=None):
            picker_window.destroy()

            if action_type == "custom_file":
                if hasattr(app, "load_custom_cover_file"):
                    app.load_custom_cover_file()

            elif action_type == "create_gradient":
                if hasattr(app, "create_custom_gradient_dialog"):
                    app.create_custom_gradient_dialog()

            elif action_type == "url_cover":
                if hasattr(app, "add_cover_from_url_dialog"):
                    app.add_cover_from_url_dialog()

            elif action_type == "remove_cover":
                if hasattr(app, "change_page_cover"):
                    app.change_page_cover("")
                else:
                    if hasattr(app, 'current_page') and app.current_page in app.pages:
                        app.pages[app.current_page]["cover"] = ""
                        if hasattr(app, "save_pages_data"): app.save_pages_data()
                        if hasattr(app, "draw_cover"): app.draw_cover("")
            else:
                if hasattr(app, "change_page_cover"):
                    app.change_page_cover(cover_key)
                else:
                    if hasattr(app, 'current_page') and app.current_page in app.pages:
                        app.pages[app.current_page]["cover"] = cover_key
                        if hasattr(app, "save_pages_data"): app.save_pages_data()
                        if hasattr(app, "draw_cover"): app.draw_cover(cover_key)

        # Кнопка швидкого видалення обкладинки
        btn_delete_top = tk.Button(
            header_frame, text="🗑️  Видалити", font=("Segoe UI", 10, "bold"),
            bg=bg_main, fg=icon_delete, activebackground=bg_main, activeforeground=icon_delete,
            relief="flat", cursor="hand2", command=lambda: select_and_close(None, action_type="remove_cover")
        )
        btn_delete_top.pack(side="right")

        # Лінія розділювач
        sep = tk.Frame(picker_window, height=1, bg=border_color)
        sep.pack(fill="x", padx=20, pady=(5, 10))

        # Скролл-зона для карток обкладинок
        frame_scroll = tk.Frame(picker_window, bg=bg_main)
        frame_scroll.pack(fill="both", expand=True, padx=20, pady=5)

        canvas = tk.Canvas(frame_scroll, bg=bg_main, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=bg_main)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=335)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill=tk.Y)

        # Генерація списку рядків обкладинок (Сортування: Спочатку кольори, потім градієнти)
        if COVERS_SOURCE:
            sorted_keys = sorted(COVERS_SOURCE.keys(),
                                 key=lambda k: 1 if COVERS_SOURCE[k].get("type") == "gradient" else 0)

            for cover_key in sorted_keys:
                config = COVERS_SOURCE[cover_key]

                def make_click_callback(ck):
                    return lambda e: select_and_close(ck)

                clean_name = config.get("text", cover_key.replace("_", " ").title())

                # Рядок вибору обкладинки
                row_frame = tk.Frame(scrollable_frame, bg=bg_card, bd=0, cursor="hand2")
                row_frame.pack(fill="x", pady=4, ipady=5)

                # Естетична іконка палітри для кожного елемента
                lbl_name = tk.Label(
                    row_frame, text=f"  🎨  {clean_name}", font=("Segoe UI", 10),
                    bg=bg_card, fg=fg_text, anchor="w"
                )
                lbl_name.pack(side="left", padx=5, fill="x", expand=True)

                # Маленький міні-квадрат попереднього перегляду кольору/градієнта справа
                preview_box = tk.Canvas(row_frame, width=24, height=24, highlightthickness=0)
                preview_box.pack(side="right", padx=12, pady=4)

                if config["type"] == "color":
                    preview_box.configure(bg=config["value"])
                else:
                    c1, c2 = config["colors"]
                    mini_grad = tk.PhotoImage(width=24, height=24)
                    color_data = []
                    for y in range(24):
                        row_colors = []
                        for x in range(24):
                            r = int(int(c1[1:3], 16) + (int(c2[1:3], 16) - int(c1[1:3], 16)) * (x / 24))
                            g = int(int(c1[3:5], 16) + (int(c2[3:5], 16) - int(c1[3:5], 16)) * (x / 24))
                            b = int(int(c1[5:7], 16) + (int(c2[5:7], 16) - int(c1[5:7], 16)) * (x / 24))
                            row_colors.append(f"#{r:02x}{g:02x}{b:02x}")
                        color_data.append(row_colors)
                    mini_grad.put(color_data, to=(0, 0, 24, 24))
                    preview_box.image = mini_grad
                    preview_box.create_image(0, 0, image=mini_grad, anchor="nw")

                # Ефекти плавного наведення мишки (Hover)
                def on_enter(e, rf=row_frame, ln=lbl_name, bg_h=active_bg):
                    rf.configure(bg=bg_h)
                    ln.configure(bg=bg_h)

                def on_leave(e, rf=row_frame, ln=lbl_name, bg_c=bg_card):
                    rf.configure(bg=bg_c)
                    ln.configure(bg=bg_c)

                # Прив'язуємо кліки до всіх частин рядка
                click_func = make_click_callback(cover_key)
                row_frame.bind("<Enter>", on_enter)
                row_frame.bind("<Leave>", on_leave)
                row_frame.bind("<Button-1>", click_func)

                lbl_name.bind("<Enter>", on_enter)
                lbl_name.bind("<Leave>", on_leave)
                lbl_name.bind("<Button-1>", click_func)

                preview_box.bind("<Button-1>", click_func)

        # --- НИЖНЯ ПАНЕЛЬ З КНОПКАМИ ДІЙ (СТИЛЬ З СКРІНШОТУ №3) ---
        footer_frame = tk.Frame(picker_window, bg=bg_main)
        footer_frame.pack(fill="x", padx=20, pady=(10, 20))

        # 1. Кнопка створення градієнта
        btn_build_grad = tk.Button(
            footer_frame, text="🌈  Створити свій градієнт...", font=("Segoe UI", 10, "bold"),
            bg=bg_btn_grad, fg=fg_btn_grad, activebackground=bg_btn_grad, activeforeground=fg_btn_grad,
            relief="flat", pady=8, cursor="hand2",
            command=lambda: select_and_close(None, action_type="create_gradient")
        )
        btn_build_grad.pack(fill="x", pady=4)

        # 2. Кнопка «🌐 Вставити посилання...»
        btn_url_cover = tk.Button(
            footer_frame, text="🌐  Вставити посилання на картинку...", font=("Segoe UI", 10, "bold"),
            bg=bg_btn_url, fg=fg_btn_url, activebackground=bg_btn_url, activeforeground=fg_btn_url,
            relief="flat", pady=8, cursor="hand2",
            command=lambda: select_and_close(None, action_type="url_cover")
        )
        btn_url_cover.pack(fill="x", pady=4)

        # 3. Кнопка завантаження власної картинки з ПК
        btn_custom = tk.Button(
            footer_frame, text="📂  Завантажити власну картинку...", font=("Segoe UI", 10, "bold"),
            bg=bg_btn_file, fg=fg_btn_file, activebackground=bg_btn_file, activeforeground=fg_btn_file,
            relief="flat", pady=8, cursor="hand2",
            command=lambda: select_and_close(None, action_type="custom_file")
        )
        btn_custom.pack(fill="x", pady=4)

    def add_cover_from_url_dialog(self):
        """Відкриває діалогове вікно для введення URL-адреси зображення з інтернету"""

        app = self
        is_dark = getattr(app, 'dark_mode', False)

        # Налаштування кольорів вікна в залежності від теми
        bg_color = "#191919" if is_dark else "#FFFFFF"
        fg_color = "#FFFFFF" if is_dark else "#191919"
        entry_bg = "#222222" if is_dark else "#F0F0F0"
        btn_bg = "#E67E22" if is_dark else "#D35400"

        # 1. Створюємо акуратне віконце для введення URL
        url_window = tk.Toplevel(app)
        url_window.title("Обкладинка за посиланням")
        url_window.geometry("460x170")
        url_window.resizable(False, False)
        url_window.configure(bg=bg_color)
        url_window.transient(app)  # Робимо вікно модальним поверх головного
        url_window.grab_set()

        lbl_prompt = tk.Label(
            url_window,
            text="🔗 Вставте пряме посилання на зображення (URL):",
            font=("Segoe UI", 10, "bold"), bg=bg_color, fg=fg_color
        )
        lbl_prompt.pack(anchor="w", padx=25, pady=(20, 5))

        # Текстове поле для вставки посилання
        entry_url = tk.Entry(url_window, font=("Segoe UI", 10), bg=entry_bg, fg=fg_color,
                             insertbackground=fg_color, relief="solid", bd=1)
        entry_url.pack(fill="x", padx=25, pady=5)
        entry_url.focus_set()

        # --- ЗАЛІЗОБЕТОННИЙ ФІКС ДЛЯ CTRL+V НА БУДЬ-ЯКІЙ РОЗКЛАДЦІ ---
        def paste_clipboard(event=None):
            """Примусово витягує текст із буфера обміну ОС та вставляє його у поле"""
            try:
                clipboard_text = url_window.clipboard_get()
                entry_url.delete(0, tk.END)
                entry_url.insert(0, clipboard_text.strip())
            except Exception:
                pass
            return "break"  # Скасовує стандартну вставку самого Tkinter, запобігаючи дублюванню

        def handle_global_paste(event):
            """Перевіряє, чи була натиснута саме клавіша V/М разом із союзом Control"""
            # 86 — це апаратний код (keycode) клавіші V/М на Windows для більшості стандартних клавіатур
            # Або якщо символ події — 'v', 'V', 'м' чи 'М'
            if event.keycode == 86 or event.char in ['v', 'V', 'м', 'М']:
                return paste_clipboard()

        # Прив'язуємо стандартні комбінації клавіш
        entry_url.bind("<Control-v>", paste_clipboard)
        entry_url.bind("<Control-V>", paste_clipboard)
        entry_url.bind("<Control-Key-m>", paste_clipboard)
        entry_url.bind("<Control-Key-M>", paste_clipboard)
        entry_url.bind("<Command-v>", paste_clipboard)  # macOS

        # Розумний загальний перехоплювач подій натискання клавіш (в обхід назв ключів Tkinter)
        entry_url.bind("<Control-Key>", handle_global_paste)

        # Залишаємо клік ПРАВОЮ кнопкою миші як швидку альтернативу
        entry_url.bind("<Button-3>", paste_clipboard)

        # Розумне авто-вставлення: якщо користувач вже скопіював URL перед тим як натиснути кнопку,
        # ми автоматично додамо його в поле, щоб не довелося тиснути комбінації
        try:
            start_text = url_window.clipboard_get().strip()
            if start_text.startswith("http://") or start_text.startswith("https://"):
                entry_url.insert(0, start_text)
        except Exception:
            pass

        # Функція, яка запускається при натисканні кнопки "Завантажити"
        def process_download():
            img_url = entry_url.get().strip()
            if not img_url:
                messagebox.showwarning("Увага", "Посилання не може бути порожнім!")
                return

            # Закриваємо вікно введення, щоб воно не заважало
            url_window.destroy()

            # Створюємо маленьке інформаційне вікно завантаження (щоб користувач бачив процес)
            loader = tk.Toplevel(app)
            loader.title("Зачекайте...")
            loader.geometry("300x100")
            loader.configure(bg=bg_color)
            loader.resizable(False, False)

            tk.Label(loader, text="📥 Завантаження обкладинки...", font=("Segoe UI", 10, "bold"),
                     bg=bg_color, fg=fg_color).pack(expand=True)
            loader.update()

            try:
                # Маскуємо запит під звичайний браузер (захист від блокувань сайтами)
                headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

                # Робимо запит до сайту
                response = requests.get(img_url, headers=headers, timeout=12, stream=True)

                if response.status_code != 200:
                    loader.destroy()
                    messagebox.showerror("Помилка", f"Сайт повернув помилку завантаження: {response.status_code}")
                    return

                # Визначаємо тип файлу (jpg, png, webp)
                content_type = response.headers.get('Content-Type', '')
                file_ext = ".jpg"
                if "png" in content_type:
                    file_ext = ".png"
                elif "webp" in content_type:
                    file_ext = ".webp"

                # Створюємо шлях до папки з обкладинками
                base_dir = os.path.dirname(os.path.abspath(__file__))
                assets_dir = os.path.join(base_dir, "assets", "covers")
                os.makedirs(assets_dir, exist_ok=True)

                # Перетворюємо URL на унікальне ім'я файлу md5 (щоб імена не повторювалися)
                url_hash = hashlib.md5(img_url.encode('utf-8')).hexdigest()
                file_name = f"net_{url_hash}{file_ext}"
                destination_path = os.path.join(assets_dir, file_name)

                # Записуємо картинку на диск шматочками
                with open(destination_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)

                # Закриваємо вікно статусу завантаження
                loader.destroy()

                # Встановлюємо завантажену обкладинку через наш залізобетонний change_page_cover
                if hasattr(app, "change_page_cover"):
                    app.change_page_cover(destination_path)
                else:
                    # План Б
                    if app.current_page in app.pages:
                        app.pages[app.current_page]["cover"] = destination_path
                        if hasattr(app, "save_pages_data"): app.save_pages_data()
                        if hasattr(app, "draw_cover"): app.draw_cover(destination_path)

            except Exception as err:
                loader.destroy()
                messagebox.showerror("Помилка мережі",
                                     f"Не вдалося завантажити зображення.\nПеревірте інтернет або посилання.\n\nДеталі: {err}")

        # Кнопка підтвердження завантаження
        btn_submit = tk.Button(
            url_window, text="Завантажити та встановити", font=("Segoe UI", 10, "bold"),
            bg=btn_bg, fg="white", activebackground=btn_bg, activeforeground="white",
            relief="flat", pady=6, command=process_download, cursor="hand2"
        )
        btn_submit.pack(fill="x", padx=25, pady=15)

    def create_custom_gradient_dialog(self):
        """Відкриває палітру кольорів для створення унікального градієнта користувача"""
        from tkinter import colorchooser, messagebox
        import theme

        app = self

        # 1. Вибираємо перший колір градієнта (лівий)
        messagebox.showinfo("Крок 1 з 2", "Виберіть ПОЧАТКОВИЙ (лівий) колір для вашого градієнта")
        color1 = colorchooser.askcolor(title="Початковий колір градієнта")[1]

        if not color1:
            return  # Скасовано

        # 2. Вибираємо druhуй колір градієнта (правий)
        messagebox.showinfo("Крок 2 з 2", "Виберіть КІНЦЕВИЙ (правий) колір для вашого градієнта")
        color2 = colorchooser.askcolor(title="Кінцевий колір градієнта")[1]

        if not color2:
            return

        try:
            # Створюємо унікальний ключ для нового градієнта
            gradient_key = f"custom_{color1[1:]}_{color2[1:]}"

            # 3. Реєструємо новий градієнт у словнику тем
            if not hasattr(theme, "COVERS"):
                theme.COVERS = {}

            theme.COVERS[gradient_key] = {
                "type": "gradient",
                "colors": [color1, color2]
            }

            # 4. Передаємо керування новому єдиному методу change_page_cover
            if hasattr(app, "change_page_cover"):
                app.change_page_cover(gradient_key)
            else:
                if hasattr(app, "draw_cover"):
                    app.draw_cover(gradient_key)

        except Exception as e:
            print(f"Помилка при створенні градієнта: {e}")

    def save_pages_backup(app_instance):
        """Глобальний рятівник для збереження даних сторінок, якщо контекст self втрачено"""
        global_vars = globals()
        pages_dict = getattr(app_instance, "pages", {})

        if "data_manager" in global_vars and hasattr(global_vars["data_manager"], "save_pages"):
            global_vars["data_manager"].save_pages(pages_dict)
        elif hasattr(app_instance, "data_manager") and hasattr(app_instance.data_manager, "save_pages"):
            app_instance.data_manager.save_pages(pages_dict)
        elif hasattr(app_instance, "save_pages"):
            app_instance.save_pages()
        else:
            # Спроба знайти через головний імпорт проекту
            try:
                import main
                if hasattr(main, "data_manager"):
                    main.data_manager.save_pages(pages_dict)
            except Exception:
                print("⚠️ Не вдалося автоматично зберегти зміни в JSON.")

    def load_custom_cover_file(self):
        """Окрема утиліта, яка відкриває провідник та зберігає обраний файл на диск"""
        from tkinter import filedialog
        import os
        import shutil

        file_path = filedialog.askopenfilename(
            title="Виберіть зображення для обкладинки",
            filetypes=[("Зображення", "*.jpg *.jpeg *.png *.webp *.bmp")]
        )

        if not file_path:
            return

        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            assets_dir = os.path.join(base_dir, "assets", "covers")
            os.makedirs(assets_dir, exist_ok=True)

            file_name = os.path.basename(file_path)
            destination_path = os.path.join(assets_dir, file_name)

            if os.path.abspath(file_path) != os.path.abspath(destination_path):
                shutil.copy(file_path, destination_path)

            if self.current_page and self.current_page in self.pages:
                self.pages[self.current_page]["cover"] = destination_path

                global_vars = globals()
                if "data_manager" in global_vars and hasattr(global_vars["data_manager"], "save_pages"):
                    global_vars["data_manager"].save_pages(self.pages)
                elif hasattr(self, "data_manager") and hasattr(self.data_manager, "save_pages"):
                    self.data_manager.save_pages(self.pages)
                elif hasattr(self, "save_pages"):
                    self.save_pages()

                self.draw_cover(destination_path)

        except Exception as e:
            print(f"Помилка завантаження файлу обкладинки: {e}")

    def change_page_cover(self, cover_name):
        if not self.current_page:
            return

        # 1. Зберігаємо назву, колір або ключ градієнта у дані сторінки
        if self.current_page in self.pages:
            self.pages[self.current_page]["cover"] = cover_name

            # БЕЗПЕЧНЕ ЗБЕРЕЖЕННЯ: шукаємо де захований data_manager
            global_vars = globals()
            if "data_manager" in global_vars and hasattr(global_vars["data_manager"], "save_pages"):
                global_vars["data_manager"].save_pages(self.pages)
            elif hasattr(self, "data_manager") and hasattr(self.data_manager, "save_pages"):
                self.data_manager.save_pages(self.pages)
            elif hasattr(self, "save_pages"):
                self.save_pages()

        # 2. ОНОВЛЕННЯ ТЛА: якщо це чистий HEX-колір, міняємо bg, інакше скидаємо
        if str(cover_name).startswith("#"):
            self.cover_canvas.config(bg=cover_name)
            self.cover_canvas.delete("all")
        else:
            bg_neutral = "#1E1E1E" if getattr(self, 'dark_mode', False) else "#F0F0F0"
            self.cover_canvas.config(bg=bg_neutral)

        # 3. Викликаємо метод малювання, який збудує градієнт
        self.draw_cover(cover_name)

    def draw_cover(self, cover_key):
        """Малює обкладинку високої чіткості та повністю зафарбовує контейнер без смуг"""
        self.cover_canvas.delete("all")

        # Визначаємо поточний колір тла залежно від теми програми
        is_dark = getattr(self, 'dark_mode', False)
        default_bg = "#191919" if is_dark else "#F7F7F7"

        # Отримуємо реальну ширину вікна
        canvas_width = self.cover_canvas.winfo_width()
        if canvas_width < 100:
            canvas_width = 850

        canvas_height = 260  # Наша фіксована висота

        # Скидаємо рамки та підганяємо розміри Canvas під контейнер тютелька в тютельку
        self.cover_canvas.config(width=canvas_width, height=canvas_height, highlightthickness=0, bd=0)
        self.cover_container.config(height=canvas_height)

        # Якщо обкладинки немає
        if not cover_key:
            self.cover_canvas.configure(bg=default_bg)
            self.cover_container.configure(bg=default_bg)
            self.cover_canvas.unbind("<Button-1>")
            self.cover_canvas.unbind("<B1-Motion>")
            return

        COVERS = getattr(theme, "COVERS", {})

        # --- 1. ПРЕСЕТИ (Колір / Градієнт) ---
        if cover_key in COVERS:
            config = COVERS[cover_key]

            if config["type"] == "color":
                chosen_color = config["value"]
                # ФІКС: Фарбуємо і Canvas, і сам контейнер в один колір, щоб прибрати смугу
                self.cover_canvas.configure(bg=chosen_color)
                self.cover_container.configure(bg=chosen_color)

            elif config["type"] == "gradient":
                c1, c2 = config["colors"]
                # ФІКС: Встановлюємо стартовий колір тла для Canvas, щоб краї не блимали сірим
                self.cover_canvas.configure(bg=c1)
                self.cover_container.configure(bg=c1)

                for i in range(canvas_width):
                    ratio = i / canvas_width
                    r = int(int(c1[1:3], 16) + (int(c2[1:3], 16) - int(c1[1:3], 16)) * ratio)
                    g = int(int(c1[3:5], 16) + (int(c2[3:5], 16) - int(c1[3:5], 16)) * ratio)
                    b = int(int(c1[5:7], 16) + (int(c2[5:7], 16) - int(c1[5:7], 16)) * ratio)
                    # Малюємо лінії строго від 0 до canvas_height (на всю висоту)
                    self.cover_canvas.create_line(i, 0, i, canvas_height, fill=f"#{r:02x}{g:02x}{b:02x}")

            self.cover_canvas.unbind("<Button-1>")
            self.cover_canvas.unbind("<B1-Motion>")
            return

        # --- 2. КАРТИНКА HD З МОЖЛИВІСТЮ ПЕРЕТЯГУВАННЯ ---
        if os.path.exists(cover_key):
            try:
                # Скидаємо тло контейнера під картинкою на дефолтне для поточної теми
                self.cover_canvas.configure(bg=default_bg)
                self.cover_container.configure(bg=default_bg)

                img = Image.open(cover_key)
                img_w, img_h = img.size

                target_ratio = canvas_width / canvas_height
                current_ratio = img_w / img_h

                if current_ratio > target_ratio:
                    crop_w = int(target_ratio * img_h)
                    offset = (img_w - crop_w) // 2
                    img = img.crop((offset, 0, offset + crop_w, img_h))
                else:
                    img_to_resize = img.resize((canvas_width, int(img_h * (canvas_width / img_w))),
                                               Image.Resampling.LANCZOS)
                    full_w, full_h = img_to_resize.size

                    start_y = int((full_h - canvas_height) * 0.4)

                    self.cover_photo_full = ImageTk.PhotoImage(img_to_resize)
                    self.cover_canvas.create_image(0, -start_y, image=self.cover_photo_full, anchor="nw",
                                                   tags="cover_img")

                    self.drag_start_y = 0
                    self.current_img_offset_y = -start_y

                    self.cover_canvas.bind("<Button-1>", self.on_cover_drag_start)
                    self.cover_canvas.bind("<B1-Motion>",
                                           lambda event: self.on_cover_drag_motion(event, canvas_height, full_h))
                    return

            except Exception as e:
                print(f"Помилка відмальовки HD обкладинки: {e}")
                self.cover_canvas.configure(bg="#E0E0E0")

    def on_cover_drag_start(self, event):
        """Запам'ятовує початкову точку кліку мишки для Drag-and-Drop"""
        self.drag_start_y = event.y

    def on_cover_drag_motion(self, event, canvas_height, full_h):
        """Логіка плавного перетягування картинки в межах кадру"""
        # Отримуємо ID нашої картинки
        img_id = self.cover_canvas.find_withtag("cover_img")
        if not img_id: return

        # Розрахунок зсуву відносно старту перетягування
        delta_y = event.y - self.drag_start_y

        # Оновлюємо поточний офсет
        new_offset_y = self.current_img_offset_y + delta_y

        # ПЕРЕВІРКА МЕЖ: Ми не можемо тягнути вище, ніж верх картинки, і нижче, ніж її кінець
        # (new_offset_y завжди від'ємне, бо anchor "nw")
        if new_offset_y > 0:
            new_offset_y = 0
        if new_offset_y < -(full_h - canvas_height):
            new_offset_y = -(full_h - canvas_height)

        # Плавно переміщуємо картинку на нову позицію
        self.cover_canvas.coords(img_id, 0, new_offset_y)

        # Оновлюємо поточні координати та точку кліку для наступного кроку
        self.current_img_offset_y = new_offset_y
        self.drag_start_y = event.y

        # Обов'язково update, щоб Tkinter відмалював кадр
        self.cover_canvas.update_idletasks()


    def open_emoji_picker(self):
        EmojiPicker(self, self.change_page_icon, dark_mode=self.dark_mode)

    def change_page_icon(self, chosen_emoji):
        self.pages[self.current_page]["icon"] = chosen_emoji
        self.btn_page_icon.configure(text=chosen_emoji)
        data_manager.save_pages(self.pages)
        self.update_sidebar_list(self.search_var.get().strip().lower())

    def change_text_color(self):
        color = colorchooser.askcolor(title="Оберіть колір тексту")
        if color[1]:
            hex_color = color[1].replace("#", "")
            tag_name = f"color_{hex_color}"
            self.txt_content.tag_configure(tag_name, foreground=color[1])
            try:
                self.txt_content.tag_add(tag_name, "sel.first", "sel.last")
            except tk.TclError:
                # Якщо виділення немає, красимо весь поточний рядок
                cursor = self.txt_content.index(tk.INSERT)
                row = cursor.split(".")[0]
                self.txt_content.tag_add(tag_name, f"{row}.0", f"{row}.end")
            self.auto_save()

    def check_markdown(self, event=None):
        try:
            cursor = self.txt_content.index(tk.INSERT)
            row = cursor.split(".")[0]
            # Отримуємо тільки поточний рядок
            line_to_cursor = self.txt_content.get(f"{row}.0", cursor)

            # Обробка посилань — єдине місце, де можна видаляти текст
            if "[[" in line_to_cursor and "]]" in line_to_cursor:
                match = re.search(r'\[\[(.*?)\]\]', line_to_cursor)
                if match:
                    # ... ваш код створення лінка (зберігся без змін) ...
                    return "break"  # Зупиняємо, бо ми замінили текст на лінк

            # Інші правила Markdown (заголовки тощо) не повинні містити
            # жорстких команд delete, якщо вони не впевнені, що це саме те правило
            if line_to_cursor.endswith("# "):
                # Застосовуємо тег, не видаляючи нічого, якщо не потрібно
                self.txt_content.tag_add("H1", f"{row}.0", f"{row}.end")

        except Exception as e:
            print(f"Помилка в Markdown: {e}")

    def insert_image_from_url(self, url, row=None, col=None):
        """Завантажує картинку з інтернету та вставляє її в текстове поле."""
        try:
            # 1. Завантаження даних
            response = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
            if response.status_code != 200:
                raise Exception(f"Сервер відповів кодом {response.status_code}")

            img_data = response.content
            pil_img = Image.open(io.BytesIO(img_data))

            # 2. Масштабування (до 400px ширини)
            max_width = 400
            w, h = pil_img.size
            if w > max_width:
                ratio = max_width / float(w)
                new_h = int(float(h) * ratio)
                pil_img = pil_img.resize((max_width, new_h), Image.Resampling.LANCZOS)

            # 3. Конвертація для Tkinter
            tk_img = ImageTk.PhotoImage(pil_img)

            # 4. Збереження посилання (запобігає видаленню картинки "сміттярем")
            if not hasattr(self, '_loaded_images'):
                self._loaded_images = []
            self._loaded_images.append(tk_img)

            # 5. Вибір позиції вставки
            if row is not None and col is not None:
                pos = f"{row}.{col}"
            else:
                pos = tk.INSERT  # Вставляємо там, де зараз курсор

            # 6. Відображення
            self.txt_content.image_create(pos, image=tk_img)
            self.txt_content.insert(pos, "\n")

            print(f"✅ Фото успішно вставлено з URL: {url}")

        except Exception as e:
            print(f"❌ Помилка при вставці фото: {e}")
            self.txt_content.insert(tk.INSERT, f"\n[Помилка завантаження фото]\n")

    def show_hotkeys_help(self, event=None):
        """Створює красиве вікно-довідку з усіма гарячими клавішами програми"""
        # Перевірка: якщо подія викликана клавіатурою, пускаємо ТІЛЬКИ фізичну кнопку H/Р (код 72)
        if event and event.keycode != 72:
            return  # Якщо натиснуто не H/Р, ігноруємо, щоб не ламати Ctrl+C / Ctrl+V

        # --- СТВОРЕННЯ ВІКНА ДОВІДКИ ---
        help_win = tk.Toplevel(self)
        help_win.title("Гарячі клавіші та Markdown")

        # Збільшуємо висоту з 450 до 540, щоб помістилися нові функції та кнопки
        help_win.geometry("520x540")
        help_win.resizable(False, False)
        help_win.configure(bg="#Fafafa")

        help_win.transient(self)
        help_win.grab_set()

        lbl_title = tk.Label(
            help_win, text="⌨️ Довідка з керування",
            font=("Segoe UI", 14, "bold"), bg="#Fafafa", fg="#1a1a1a"
        )
        lbl_title.pack(pady=(15, 10))

        style = ttk.Style()
        style.configure("Help.Treeview", font=("Segoe UI", 10), rowheight=26)
        style.configure("Help.Treeview.Heading", font=("Segoe UI", 10, "bold"))

        tree = ttk.Treeview(help_win, columns=("Key", "Action"), show="headings", style="Help.Treeview")
        tree.heading("Key", text="Клавіші / Символи")
        tree.heading("Action", text="Що робить функція")

        tree.column("Key", width=180, anchor="w")
        tree.column("Action", width=300, anchor="w")

        hotkeys_data = [
            ("Введення на початку рядка:", "---------------------------------------"),
            ("# + Пропуск", "Заголовок великий (H1)"),
            ("## + Пропуск", "Заголовок середній (H2)"),
            ("### + Пропуск", "Заголовок малий (H3)"),
            ("[] + Пропуск", "Створити чекбокс (☐)"),
            ("> + Пропуск", "Створити блок цитати (курсив + сірий)"),
            ("* або - + Пропуск", "Створити маркований список (•)"),
            ("Введення в будь-якому місці:", "---------------------------------------"),
            ("[[Назва сторінки]]", "Створити Wiki-посилання на сторінку"),
            ("Клік мишкою по лінку", "Миттєвий перехід на цю сторінку"),
            ("(  {  [  \"  '", "Автоматичне закриття парного символу"),
            ("Гарячі клавіші:", "---------------------------------------"),
            ("Ctrl + H", "Відкрити це вікно довідки (працює і як Ctrl+Р)"),
            ("F11", "Увімкнути/Вимкнути фокусний режим (Zen)"),
            ("Ctrl + B", "Зробити текст ЖИРНИМ (працює і як Ctrl+И)"),
            ("Ctrl + I", "Зробити текст КУРСИВОМ (працює і як Ctrl+Ш)"),
            ("Ctrl + U", "Зробити текст ПІДКРЕСЛЕНИМ (працює і як Ctrl+Г)"),
            ("Ctrl + Z", "Скасувати останню дію (Undo)"),
            ("Робота з зображеннями:", "---------------------------------------"),
            ("Ctrl + Shift + I", "Вставити картинку з буфера (Ctrl+Shift+Ш)"),
        ]

        for key, action in hotkeys_data:
            tree.insert("", tk.END, values=(key, action))

        tree.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        btn_close = tk.Button(
            help_win, text="Зрозуміло", font=("Segoe UI", 10),
            bg="#2383E2", fg="white", bd=0, padx=15, pady=5,
            cursor="hand2", command=help_win.destroy
        )
        btn_close.pack(pady=(0, 15))

        help_win.bind("<Escape>", lambda e: help_win.destroy())

        # Повертаємо фокус у текст після закриття вікна
        self.txt_content.focus_set()

        return "break"

    def toggle_zen_mode(self, event=None):
        if not hasattr(self, '_zen_active'):
            self._zen_active = False

        self._zen_active = not self._zen_active
        print(f"Статус Zen Mode: {self._zen_active}")  # Бачимо, чи змінюється змінна

        if self._zen_active:
            if hasattr(self, 'sidebar'):
                print("Ховаємо сайдбар...")
                self.sidebar.pack_forget()
            else:
                print("Помилка: self.sidebar не знайдено!")
        else:
            if hasattr(self, 'sidebar'):
                print("Повертаємо сайдбар...")
                self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        self.update_idletasks()
        return "break"

    def trigger_slash_menu(self, event):
        cursor_index = self.txt_content.index(tk.INSERT)
        row, col = cursor_index.split(".")
        line_text = self.txt_content.get(f"{row}.0", cursor_index)
        if line_text == "/":
            SlashMenu(self, self.txt_content, self.apply_slash_command, dark_mode=self.dark_mode)

    def apply_slash_command(self, tag):
        try:
            cursor_index = self.txt_content.index(tk.INSERT)
            row, col = cursor_index.split(".")
            self.txt_content.delete(f"{row}.0", cursor_index)

            if tag in ["H1", "H2", "H3"]:
                self.txt_content.tag_add(tag, f"{row}.0", f"{row}.end")
            elif tag == "TODO":
                self.txt_content.insert(f"{row}.0", "☐ ")
            elif tag == "BULLET":
                self.txt_content.insert(f"{row}.0", "• ")

            self.auto_save()
            self.update_status_bar()
        except tk.TclError:
            pass

    def toggle_favorite(self):
        is_fav = self.pages[self.current_page].get("is_favorite", False)
        self.pages[self.current_page]["is_favorite"] = not is_fav
        data_manager.save_pages(self.pages)
        self.update_favorite_button_ui()
        self.update_sidebar_list(self.search_var.get().strip().lower())

    def update_favorite_button_ui(self):
        is_fav = self.pages[self.current_page].get("is_favorite", False)
        if is_fav:
            self.btn_favorite.configure(text="⭐ В обраному", fg=theme.ACCENT_COLOR if self.dark_mode else "#E5A93C")
        else:
            text_color = theme.DARK_TEXT_MAIN if self.dark_mode else theme.LIGHT_TEXT_MAIN
            self.btn_favorite.configure(text="☆ Додати в обране", fg=text_color)

    # --- МАРКЕРИ ТА КЛІКИ НА БАЗИ ДАНИХ ---
    def insert_kanban_board(self):
        b_id = str(random.randint(1000, 9999))
        self.txt_content.insert(tk.INSERT, f"\n[📊 КАНБАН-ДОШКА ID: {b_id}]\n")
        self.auto_save()

    def insert_db_list(self):
        l_id = str(random.randint(1000, 9999))
        self.txt_content.insert(tk.INSERT, f"\n[📝 СПИСОК ЗАВДАНЬ ID: {l_id}]\n")
        self.auto_save()

    def on_text_click(self, event):
        try:
            line_idx = self.txt_content.index(f"@{event.x},{event.y}").split(".")[0]
            line_text = self.txt_content.get(f"{line_idx}.0", f"{line_idx}.end").strip()

            # Обробка чекбоксів
            if line_text.startswith("☐ "):
                self.txt_content.delete(f"{line_idx}.0", f"{line_idx}.2")
                self.txt_content.insert(f"{line_idx}.0", "☑ ")
                self.txt_content.tag_add("completed", f"{line_idx}.0", f"{line_idx}.end")
                self.auto_save()
                self.update_status_bar()
                return
            elif line_text.startswith("☑ "):
                self.txt_content.delete(f"{line_idx}.0", f"{line_idx}.2")
                self.txt_content.insert(f"{line_idx}.0", "☐ ")
                self.txt_content.tag_remove("completed", f"{line_idx}.0", f"{line_idx}.end")
                self.auto_save()
                self.update_status_bar()
                return

            # Обробка Кліку на Бази Даних
            if "[📊 КАНБАН-ДОШКА ID:" in line_text:
                board_id = line_text.split("ID:")[1].replace("]", "").strip()
                database_ui.KanbanWindow(self, board_id, self.pages[self.current_page], self.dark_mode)
            elif "[📝 СПИСОК ЗАВДАНЬ ID:" in line_text:
                list_id = line_text.split("ID:")[1].replace("]", "").strip()
                database_ui.SimpleListWindow(self, list_id, self.pages[self.current_page], self.dark_mode)
        except Exception:
            pass

    def on_link_click(self, event):
        """Обробляє натискання на Wiki-посилання у тексті."""
        try:
            # 1. Визначаємо індекс символу, на який натиснули
            position = self.txt_content.index(f"@{event.x},{event.y}")
        except Exception:
            return

        # 2. Отримуємо список усіх інтервалів, де є тег "link"
        ranges = self.txt_content.tag_ranges("link")

        # 3. Перебираємо всі посилання в тексті
        for i in range(0, len(ranges), 2):
            start = ranges[i]
            end = ranges[i + 1]

            # 4. Перевіряємо, чи позиція кліку лежить всередині інтервалу тегу
            if self.txt_content.compare(position, ">=", start) and self.txt_content.compare(position, "<", end):

                # 5. Отримуємо текст посилання і очищуємо його від дужок
                raw_text = self.txt_content.get(start, end)
                page_name = raw_text.replace("[[", "").replace("]]", "").strip()

                # 6. Перевіряємо, чи сторінка існує
                if page_name in self.pages:
                    # Зберігаємо поточну роботу перед переходом
                    self.auto_save()

                    # Завантажуємо нову сторінку
                    self.load_page_content(page_name)

                    # Оновлюємо вибір у дереві сайдбару
                    if hasattr(self, 'pages_tree'):
                        for item in self.pages_tree.get_children():
                            if self.pages_tree.item(item, "text") == page_name:
                                self.pages_tree.selection_set(item)
                                self.pages_tree.see(item)
                                break
                else:
                    # Можна додати сповіщення, якщо сторінка не знайдена
                    print(f"Сторінка '{page_name}' не знайдена.")

                return "break"  # Зупиняємо обробку події далі

    def auto_save(self, event=None):
        if not self.txt_content.winfo_exists() or not self.current_page:
            return

        # 1. Спочатку оновлюємо всі теги, щоб вони були актуальними
        self.scan_for_links()

        # 2. Динамічна перевірка рядків для маркерів баз даних
        num_lines = int(self.txt_content.index('end-1c').split('.')[0])
        for row in range(1, num_lines + 1):
            line_text = self.txt_content.get(f"{row}.0", f"{row}.end")
            if line_text.strip().startswith("[📊 КАНБАН") or line_text.strip().startswith("[📝 СПИСОК"):
                self.txt_content.tag_add("db_marker", f"{row}.0", f"{row}.end")

        # 3. Примусове підняття тегів (важливо для коректного відображення поверх інших)
        self.txt_content.tag_raise("link")
        self.txt_content.tag_raise("db_marker")

        try:
            # 4. Отримуємо дамп з тегами
            raw_dump = self.txt_content.dump("1.0", "end-1c", text=True, tag=True)

            # 5. Фільтруємо системні теги, залишаючи лише наші кастомні
            clean_dump = []
            for key, value, index in raw_dump:
                # Ігноруємо системні теги виділення та порожні значення
                if value in ["sel", "insert"]:
                    continue
                clean_dump.append([key, value, index])

            # 6. Збереження даних у словник
            self.pages[self.current_page]["dump"] = clean_dump
            self.pages[self.current_page]["icon"] = self.btn_page_icon.cget("text")

            # 7. Запис на диск
            data_manager.save_pages(self.pages)

            # 8. Індикація успішного збереження
            if hasattr(self, 'lbl_todo_stats') and self.lbl_todo_stats.winfo_exists():
                self.lbl_todo_stats.config(text=" Saved 💾", foreground="#2ecc71")
                self.after(1500,
                           lambda: self.lbl_todo_stats.config(text="") if self.lbl_todo_stats.winfo_exists() else None)

        except Exception as e:
            print(f"Помилка при автозбереженні: {e}")

    def scan_for_links(self):
        # 1. Видаляємо лише старі теги "link"
        self.txt_content.tag_remove("link", "1.0", tk.END)

        content = self.txt_content.get("1.0", "end-1c")
        import re

        # 2. Додаємо теги
        for match in re.finditer(r"\[\[(.*?)\]\]", content):
            start = f"1.0 + {match.start()} chars"
            end = f"1.0 + {match.end()} chars"
            self.txt_content.tag_add("link", start, end)

        # 3. КРИТИЧНЕ ВИПРАВЛЕННЯ:
        # Робимо тег "link" вищим за всі інші теги (bold, italic, колір)
        self.txt_content.tag_raise("link")

        # Конфігурація має бути тут, щоб вона оновлювалася для кожного нового "link"
        self.txt_content.tag_configure("link", foreground="#2383E2", underline=True)

    def load_page_content(self, page_name):
        if page_name not in self.pages:
            return

        self.current_page = page_name
        page_data = self.pages[page_name]

        # --- СУПЕР-ЗАХИЩЕНЕ ОНОВЛЕННЯ ОБКЛАДИНКИ ---
        # Перевіряємо, чи є взагалі обкладинка. Якщо немає — беремо дефолтну з теми
        cover_color = page_data.get("cover")
        if not cover_color:
            cover_color = getattr(theme, 'DEFAULT_COVER', "#4c0099")

        # Перевіряємо, чи це HEX-код кольору
        if str(cover_color).startswith("#"):
            self.cover_canvas.config(bg=cover_color)
            self.cover_canvas.delete("all")
        else:
            # Перевіряємо, чи така назва градієнта взагалі існує в нашому словнику тем
            has_covers_dict = hasattr(theme, 'COVERS')
            cover_exists = has_covers_dict and (cover_color in theme.COVERS)

            if cover_exists:
                self.cover_canvas.config(bg="#F0F0F0")
                if hasattr(self, 'draw_cover'):
                    try:
                        self.draw_cover(cover_color)
                    except Exception as e:
                        print(f"Помилка малювання градієнта: {e}")
                        self.cover_canvas.config(bg="#4c0099")  # відкат на безпечний колір
            else:
                # Якщо назва градієнта бита або порожня — просто ставимо стандартний колір, без малювання ліній
                self.cover_canvas.config(bg="#4c0099")
                self.cover_canvas.delete("all")
        # -----------------------------------------------------

        # Оновлюємо інтерфейс заголовка
        self.btn_page_icon.config(text=page_data.get("icon", "📝"))
        self.title_var.set(page_name)

        # Тимчасово відключаємо undo, щоб завантаження тексту не забивало стек Ctrl+Z
        self.txt_content.config(undo=False)
        self.txt_content.delete("1.0", tk.END)

        # ВАРІАНТ А: Завантаження з нового надійного ДАМПУ
        if "dump" in page_data:
            # Крок 1: Вставляємо тільки чистий текст
            for item in page_data["dump"]:
                dtype, val, idx = item
                if dtype == "text":
                    self.txt_content.insert(idx, val)

            # Крок 2: Накладаємо всі збережені теги (bold, italic, db_marker тощо)
            for item in page_data["dump"]:
                dtype, val, idx = item
                if dtype == "tagon":
                    end_idx = "end"
                    for sub_item in page_data["dump"]:
                        if sub_item[0] == "tagoff" and sub_item[1] == val and self.txt_content.compare(sub_item[2],
                                                                                                       ">=", idx):
                            end_idx = sub_item[2]
                            break
                    self.txt_content.tag_add(val, idx, end_idx)

        # ВАРІАНТ Б: Зворотна сумісність зі старим форматом по рядках
        elif "blocks" in page_data:
            for block in page_data["blocks"]:
                text = block.get("text", "")
                tags = block.get("tags", [])

                current_index = self.txt_content.index("end-1c")
                self.txt_content.insert(tk.END, text + "\n")

                row = current_index.split('.')[0]
                for tag in tags:
                    self.txt_content.tag_add(tag, f"{row}.0", f"{row}.end")

            if self.txt_content.get("1.0", tk.END).endswith("\n\n"):
                self.txt_content.delete("end-2c", "end-1c")

        # Вмикаємо функцію Undo назад
        self.txt_content.config(undo=True)

        # Оновлюємо статус-бар зі словами/символами
        self.update_status_bar()

    def update_column_layout(self, row, num_cols):
        # 1. Очищуємо рядок від старих колонок
        for widget in row.winfo_children():
            # Залишаємо кнопку видалення або перестворюємо все
            if not isinstance(widget, tk.Button):
                widget.destroy()

        # 2. Перестворюємо колонки (виклик логіки створення з add_columns)
        # Для цього найкраще винести логіку створення колонок в окремий метод
        self.create_cols_inside_row(row, num_cols)

    def safe_destroy_widget(self, widget, widget_list):
        """
        Видаляє віджет і оновлює список віджетів, видаляючи з нього
        посилання на знищені об'єкти.
        """
        if widget and widget.winfo_exists():
            widget.destroy()

        # Очищуємо список: залишаємо тільки ті віджети, які ще існують
        return [item for item in widget_list if item["widget"].winfo_exists()]

    def add_columns(self, num_cols=2):
        """Додає рядок з вказаною кількістю колонок (2 або 3)."""
        c = theme.THEMES["dark" if self.dark_mode else "light"]

        # 1. Контейнер рядка
        row = tk.Frame(self.txt_content, bg=c["bg_main"])
        self.txt_content.window_create(tk.END, window=row)
        self.txt_content.insert(tk.END, "\n")

        # Налаштування сітки (динамічно для будь-якої кількості колонок)
        for i in range(num_cols):
            row.grid_columnconfigure(i, weight=1)

        # 2. Створення колонок
        for i in range(num_cols):
            col = tk.Text(row, height=5, bg=c["bg_input"], fg=c["text_main"],
                          bd=0, highlightthickness=1, highlightbackground=c["border"],
                          font=("Segoe UI", 11), padx=10, pady=10)

            # Фокус та стилізація
            col.bind("<FocusIn>", lambda e, w=col: w.config(highlightbackground=c["accent"]))
            col.bind("<FocusOut>", lambda e, w=col: w.config(highlightbackground=c["border"]))

            col.grid(row=0, column=i, sticky="nsew", padx=5, pady=5)
            self.register_widget(col, "col", is_button=False)

        # 3. Кнопка видалення (покращена)
        btn_del = tk.Button(row, text="×", command=row.destroy,
                            bg=c["bg_main"], fg=c["bg_main"],
                            bd=0, activebackground=c["bg_main"],
                            font=("Segoe UI", 12, "bold"))
        btn_del.grid(row=0, column=num_cols, sticky="ne")

        # 4. Контекстне меню (права кнопка миші)
        context_menu = tk.Menu(row, tearoff=0)
        context_menu.add_command(label="2 колонки", command=lambda: self.update_column_layout(row, 2))
        context_menu.add_command(label="3 колонки", command=lambda: self.update_column_layout(row, 3))
        context_menu.add_separator()
        context_menu.add_command(label="Видалити блок", command=row.destroy)

        # Прив'язка до правої кнопки миші
        row.bind("<Button-3>", lambda e: context_menu.post(e.x_root, e.y_root))

        # Ефект появи кнопки
        row.bind("<Enter>", lambda e: btn_del.config(fg=c["text_muted"]))
        row.bind("<Leave>", lambda e: btn_del.config(fg=c["bg_main"]))

    def create_text_block(self, parent, c):
        """Допоміжний метод для створення однакових колонок."""
        txt = tk.Text(parent, height=5, bg=c["bg_input"], fg=c["text_main"],
                      bd=0, highlightthickness=1, highlightbackground=c["border"], font=("Segoe UI", 11))
        return txt

    def apply_theme(self):
        """Встановлює тему додатка та очищує список віджетів від 'сміття'."""
        theme_name = "dark" if self.dark_mode else "light"
        c = theme.THEMES[theme_name]

        # --- ВИПРАВЛЕНО: прибрано active_button, якого немає в theme.py ---
        if hasattr(self, 'btn_add_cols'):
            self.btn_add_cols.config(
                bg=c["bg_button"],
                fg=c["text_main"],
                activebackground=c["bg_button"]  # Використовуємо існуючий ключ
            )

        # 0. Головне вікно та основні елементи
        self.config(bg=c["bg_main"])
        self.sidebar.config(bg=c["bg_sidebar"])
        self.lbl_logo.config(bg=c["bg_sidebar"], fg=c["text_main"])
        self.entry_search.config(bg=c["bg_input"], fg=c["text_main"],
                                 insertbackground=c["cursor"],
                                 highlightbackground=c["border"])

        # Оновлення кнопок сайдбару
        for widget in self.sidebar.winfo_children():
            if isinstance(widget, tk.Button):
                widget.config(bg=c["bg_sidebar"], fg=c["text_main"],
                              activebackground=c["bg_button"], activeforeground=c["text_main"])

        # 2. Treeview
        style = ttk.Style()
        style.theme_use(c["tree"])
        style.configure("Treeview", background=c["bg_sidebar"], foreground=c["text_main"],
                        fieldbackground=c["bg_sidebar"], bordercolor=c["bg_sidebar"])

        # 3-4. Головна область, редактор
        self.main_area.config(bg=c["bg_main"])
        self.toolbar.config(bg=c["bg_main"])
        self.title_frame.config(bg=c["bg_main"])

        # Перевірка на існування перед конфігурацією (щоб уникнути помилок)
        if hasattr(self, 'btn_page_icon'):
            self.btn_page_icon.config(bg=c["bg_main"], fg=c["text_main"], activebackground=c["bg_main"])

        self.entry_title.config(bg=c["bg_main"], fg=c["text_main"], insertbackground=c["cursor"])
        self.txt_content.config(bg=c["bg_main"], fg=c["text_main"], insertbackground=c["cursor"])

        # 5. Кнопки тулбару
        for widget in self.toolbar.winfo_children():
            if isinstance(widget, tk.Button):
                widget.config(bg=c["bg_button"], fg=c["text_main"],
                              activebackground=c["bg_button"], activeforeground=c["text_main"])

        # Обкладинка та статус-бар
        self.cover_container.config(bg=c["bg_main"])
        self.cover_canvas.config(bg=c["bg_main"])
        self.btn_change_cover.config(bg=c["bg_button"], fg=c["text_main"], activebackground=c["bg_button"])
        self.status_bar.config(bg=c["bg_main"])
        self.lbl_stats.config(bg=c["bg_main"], fg=c["text_muted"])
        self.lbl_todo_stats.config(bg=c["bg_main"], fg=c["text_muted"])

        # Markdown теги
        for tag in ["H1", "H2", "H3"]:
            self.txt_content.tag_configure(tag, foreground=c["text_main"])

        # Мовні кнопки (перевірка на існування, щоб не було помилок)
        if hasattr(self, 'btn_lang_ua'):
            for btn in [self.btn_lang_ua, self.btn_lang_en]:
                btn.config(bg=c["bg_button"], fg=c["text_main"], activebackground=c["bg_sidebar"],
                           activeforeground=c["text_main"], bd=0)

        if hasattr(self, 'lang_frame'):
            self.lang_frame.config(bg=c["bg_sidebar"])

        # 6. БЕЗПЕЧНЕ оновлення динамічних віджетів
        valid_widgets = []
        if hasattr(self, 'translatable_widgets'):
            for item in self.translatable_widgets:
                widget = item.get("widget")
                if widget and widget.winfo_exists():
                    try:
                        widget.config(bg=c["bg_input"], fg=c["text_main"])
                        valid_widgets.append(item)
                    except tk.TclError:
                        pass
            self.translatable_widgets = valid_widgets

    def toggle_theme(self):
        """Цей метод викликається при натисканні на кнопку '🌙 Тема'"""
        self.dark_mode = not self.dark_mode

        # 1. Оновлюємо словник кольорів (якщо ви це робите в apply_theme, переконайтеся, що тут теж оновлено)
        self.colors = theme.THEMES["dark" if self.dark_mode else "light"]

        # 2. Застосовуємо загальні стилі
        self.apply_theme()

        # 3. Синхронний фікс для AI-панелі
        if hasattr(self, 'ai_panel'):
            bg_main = self.colors["bg_main"]
            text_main = self.colors["text_main"]
            bg_input = self.colors["bg_input"]

            self.ai_panel.configure(bg=bg_main)
            self.ai_output.configure(bg=bg_input, fg=text_main)
            self.ai_input.configure(bg=bg_input, fg=text_main)
            # Також можна оновити заголовок
            # self.ai_label.configure(bg=bg_main, fg=text_main)

        # --- ВАШ ФІКС ДЛЯ ОБКЛАДИНКИ ---
        new_bg = self.colors["bg_main"]  # Використовуємо словник замість хардкоду
        self.cover_container.configure(bg=new_bg)
        self.cover_canvas.configure(bg=new_bg)

        if self.current_page and self.current_page in self.pages:
            current_cover = self.pages[self.current_page].get("cover")
            self.draw_cover(current_cover)

        # Додаємо оновлення для AI панелі
        if hasattr(self, 'ai_panel'):
            self.update_ai_panel_theme()

        self.update_idletasks()

    def update_status_bar(self):
        if not hasattr(self, 'lbl_stats') or self.lbl_stats is None:
            return
        raw_text = self.txt_content.get("1.0", "end-1c")
        self.lbl_stats.configure(
            text=f"Символів: {len(raw_text)}  |  Слів: {len(raw_text.split()) if raw_text.strip() else 0}")
        todo_total = raw_text.count("☐ ") + raw_text.count("☑ ")
        todo_done = raw_text.count("☑ ")
        if todo_total > 0:
            self.lbl_todo_stats.configure(
                text=f"📋 Завдання: {todo_done} з {todo_total} ({int((todo_done / todo_total) * 100)}%) ")
        else:
            self.lbl_todo_stats.configure(text="")

    def handle_auto_closing(self, event):
        """Автоматичне закриття дужок та лапок."""
        pairs = {
            '(': ')',
            '[': ']',
            '{': '}',
            '"': '"',
            "'": "'"
        }

        if event.char in pairs:
            # Вставляємо пару
            self.txt_content.insert(tk.INSERT, pairs[event.char])
            # Переміщуємо курсор назад між ними
            self.txt_content.mark_set(tk.INSERT, f"{tk.INSERT}-1c")
            return "break"  # Блокуємо стандартну поведінку, щоб не вставити дужку двічі
        return None

    def on_key_release(self, event=None):
        if not event:
            return

        # 1. Автозакриття (наш новий метод)
        if self.handle_auto_closing(event) == "break":
            # Якщо дужка оброблена, ми повертаємось (не чіпаємо Markdown)
            return

        # 2. Якщо це не дужка, тоді запускаємо Markdown (перевірка посилань тощо)
        self.check_markdown(event)

        # 3. Інші системні оновлення
        self.auto_save()
        self.update_status_bar()

    def on_key_press_handler(self, event):
        # Спочатку пробуємо автозакриття
        if self.handle_auto_closing(event) == "break":
            return "break"  # Зупиняємо друк символу

        # Далі дозволяємо Tkinter вставити символ як зазвичай
        return None

    def on_search_change(self, *args):
        self.update_sidebar_list(self.search_var.get().strip().lower())

    def open_calendar(self):
        CalendarWindow(self, self.insert_date, dark_mode=self.dark_mode)

    def insert_date(self, date_string):
        start_index = self.txt_content.index(tk.INSERT)
        self.txt_content.insert(start_index, f" {date_string} ")
        end_index = self.txt_content.index(tk.INSERT)
        self.txt_content.tag_add("date_tag", start_index, end_index)
        self.auto_save()
        self.update_status_bar()

    def apply_font_style(self, style):
        try:
            # Визначаємо ім'я тегу
            tag_name = f"style_{style}"

            # Налаштовуємо шрифт залежно від стилю
            if style == "bold":
                self.txt_content.tag_configure(tag_name, font=(theme.FONT_FAMILY, theme.FONT_SIZE_BODY, "bold"))
            elif style == "italic":
                self.txt_content.tag_configure(tag_name, font=(theme.FONT_FAMILY, theme.FONT_SIZE_BODY, "italic"))
            elif style == "underline":
                self.txt_content.tag_configure(tag_name, underline=True)

            # Застосовуємо до виділеного тексту
            self.txt_content.tag_add(tag_name, "sel.first", "sel.last")
        except tk.TclError:
            pass  # Якщо нічого не виділено, нічого не робимо

    def show_command_palette(self, event=None):
        pass  # Заглушка під палітру команд

    def trigger_cloud_sync(self):
        pass  # Заглушка під роботу з Gist API

    def export_to_html(self):
        page_name = self.current_page
        if not page_name or page_name not in self.pages:
            return

        page_icon = self.pages[page_name].get("icon", "📄")
        cover_name = self.pages[page_name].get("cover", theme.DEFAULT_COVER)
        cover_config = theme.COVERS.get(cover_name, theme.COVERS[theme.DEFAULT_COVER])

        file_path = filedialog.asksaveasfilename(
            defaultextension=".html", filetypes=[("HTML файли", "*.html"), ("Усі файли", "*.*")],
            initialfile=f"{page_name}.html", title="Експорт сторінки"
        )
        if not file_path:
            return
        if not file_path:
            print("Користувач скасував вибір файлу або шлях пустий")
            return

        print(f"Спроба записати файл у: {file_path}")  # <-- ЦЕЙ ПРИНТ ВАЖЛИВИЙ

        # Налаштування стилю обкладинки для HTML
        if cover_config["type"] == "color":
            html_cover_style = f"background-color: {cover_config['value']};"
        else:
            html_cover_style = f"background: linear-gradient(90deg, {cover_config['colors'][0]}, {cover_config['colors'][1]});"

        # Базовий шаблон HTML-документа
        html_content = f"""<!DOCTYPE html>
   <html>
   <head>
       <meta charset="utf-8">
       <title>{page_icon} {page_name}</title>
       <style>
           body {{ font-family: 'Segoe UI', sans-serif; color: #37352f; max-width: 700px; margin: 0 auto; padding: 0 20px 40px 20px; line-height: 1.6; }}
           .html-cover {{ width: 100vw; position: relative; left: 50%; right: 50%; margin-left: -50vw; margin-right: -50vw; height: 160px; {html_cover_style} margin-bottom: 30px; }}
           .header-container {{ display: flex; align-items: center; margin-bottom: 10px; }}
           .page-icon {{ font-size: 2.5em; margin-right: 15px; }}
           h1 {{ font-size: 2.2em; margin: 0; color: #37352f; }}
           h2 {{ font-size: 1.5em; margin-top: 24px; margin-bottom: 8px; }}
           h3 {{ font-size: 1.25em; margin-top: 16px; margin-bottom: 4px; }}
           p {{ margin: 4px 0; min-height: 1.2em; }}
           .todo-item {{ display: flex; align-items: center; margin: 4px 0; }}
           .todo-checkbox {{ margin-right: 8px; font-size: 1.1em; cursor: default; }}
           .completed {{ text-decoration: line-through; color: #a0a0a0; }}
           .date-badge {{ background-color: #e8f4fe; color: #2383e2; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 0.9em; }}
           .db-badge {{ background-color: #f3e5f5; color: #9a48d0; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 0.9em; }}
           .bold {{ font-weight: bold; }}
           .italic {{ font-style: italic; }}
           .underline {{ text-decoration: underline; }}
       </style>
   </head>
   <body>
       <div class="html-cover"></div>
       <div class="header-container">
           <span class="page-icon">{page_icon}</span>
           <h1>{page_name}</h1>
       </div>
       <hr style="border: 0; border-top: 1px solid #e0e0e0; margin-bottom: 30px;">
   """

        # Порядковий аналіз тексту та його тегів напряму з текстового віджета
        num_lines = int(self.txt_content.index('end-1c').split('.')[0])

        for row in range(1, num_lines + 1):
            line_text = self.txt_content.get(f"{row}.0", f"{row}.end")
            if not line_text.strip() and row == num_lines:
                continue  # Ігноруємо порожній рядок в самому кінці

            # Отримуємо всі теги, які діють на початку цього рядка
            tags = self.txt_content.tag_names(f"{row}.0")

            # Визначаємо інлайнові стилі (колір тексту)
            inline_style = ""
            for tag in tags:
                if tag.startswith("color_"):
                    inline_style = f' style="color: #{tag.split("_")[1]};"'
                    break

            # Перевіряємо форматування абзаців та списків
            if "H1" in tags:
                html_content += f"    <h1{inline_style}>{line_text}</h1>\n"
            elif "H2" in tags:
                html_content += f"    <h2{inline_style}>{line_text}</h2>\n"
            elif "H3" in tags:
                html_content += f"    <h3{inline_style}>{line_text}</h3>\n"
            elif line_text.startswith("☐ ") or line_text.startswith("☑ ") or "completed" in tags:
                is_completed = line_text.startswith("☑ ") or "completed" in tags
                clean_text = line_text[2:] if (line_text.startswith("☐ ") or line_text.startswith("☑ ")) else line_text
                status_class = ' class="todo-item completed"' if is_completed else ' class="todo-item"'
                box_char = "☑" if is_completed else "☐"
                html_content += f'    <div{status_class}><span class="todo-checkbox">{box_char}</span><span{inline_style}>{clean_text}</span></div>\n'
            elif "date_tag" in tags:
                html_content += f"    <p{inline_style}><span class=\"date-badge\">📅 {line_text.strip()}</span></p>\n"
            elif "db_marker" in tags:
                html_content += f"    <p{inline_style}><span class=\"db-badge\">{line_text.strip()}</span></p>\n"
            else:
                # Додаємо підтримку базових стилів для звичайних абзаців через класи
                classes = []
                if "bold" in tags: classes.append("bold")
                if "italic" in tags: classes.append("italic")
                if "underline" in tags: classes.append("underline")

                class_attr = f' class="{" ".join(classes)}"' if classes else ""
                html_content += f"    <p{class_attr}{inline_style}>{line_text}</p>\n"

        html_content += "</body>\n</html>"


if __name__ == "__main__":
    app = NotionApp()
    app.mainloop()
