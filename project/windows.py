import hashlib
import os
import requests
import tkinter as tk
from tkinter import messagebox
import theme



class CoverPickerWindow(tk.Toplevel):
    def __init__(self, parent, on_select_callback, dark_mode=False):
        super().__init__(parent)
        self.title("Галерея обкладинок")
        self.geometry("450x640")  # Ідеальний розмір для кінематографічних карток
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.on_select_callback = on_select_callback
        self.dark_mode = dark_mode

        # Преміальна палітра кольорів (Notion Style)
        if dark_mode:
            self.bg_main = getattr(theme, 'DARK_BG_MAIN', "#191919")
            self.bg_card = getattr(theme, 'DARK_BG_SIDEBAR', "#222222")
            self.fg_text = getattr(theme, 'DARK_TEXT_MAIN', "#FFFFFF")
            self.border_color = "#333333"
            self.active_bg = "#2D2D2D"
            self.icon_delete = "#E74C3C"
            self.bg_btn_grad = "#1A3322"; self.fg_btn_grad = "#2ECC71"
            self.bg_btn_url = "#332418";  self.fg_btn_url = "#E67E22"
            self.bg_btn_file = "#132533"; self.fg_btn_file = "#3498DB"
        else:
            self.bg_main = getattr(theme, 'LIGHT_BG_MAIN', "#FFFFFF")
            self.bg_card = getattr(theme, 'LIGHT_BG_SIDEBAR', "#FBFBFB")
            self.fg_text = getattr(theme, 'LIGHT_TEXT_MAIN', "#191919")
            self.border_color = "#E0E0E0"
            self.active_bg = "#F1F1F1"
            self.icon_delete = "#C0392B"
            self.bg_btn_grad = "#EBF7EE"; self.fg_btn_grad = "#27AE60"
            self.bg_btn_url = "#FEF5E7";  self.fg_btn_url = "#D35400"
            self.bg_btn_file = "#EBF3FA"; self.fg_btn_file = "#1A62B0"

        self.configure(bg=self.bg_main)

        # --- ХЕДЕР ВІКНА ---
        header_frame = tk.Frame(self, bg=self.bg_main)
        header_frame.pack(fill="x", padx=24, pady=(18, 5))

        lbl_title = tk.Label(header_frame, text="🖼️ Галерея стилів", font=("Segoe UI", 12, "bold"), bg=self.bg_main, fg=self.fg_text)
        lbl_title.pack(side="left")

        btn_delete_top = tk.Button(
            header_frame, text="🗑️ Скинути", font=("Segoe UI", 9, "bold"),
            bg=self.bg_main, fg=self.icon_delete, activebackground=self.bg_main, activeforeground=self.icon_delete,
            relief="flat", cursor="hand2", command=lambda: self.select_cover("")
        )
        btn_delete_top.pack(side="right")

        tk.Frame(self, height=1, bg=self.border_color).pack(fill="x", padx=24, pady=10)

        # --- СКРОЛ-КОНТЕЙНЕР ---
        frame_scroll = tk.Frame(self, bg=self.bg_main)
        frame_scroll.pack(fill="both", expand=True, padx=20, pady=5)

        canvas = tk.Canvas(frame_scroll, bg=self.bg_main, highlightthickness=0)
        scrollbar = tk.Scrollbar(frame_scroll, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.bg_main)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=385)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Зберігаємо посилання на картинки у self, щоб Python не видаляв їх із пам'яті (Garbage Collection)
        self.keep_alive_images = {}

        # --- ГЕНЕРАЦІЯ КАРТОК ПРЕСЕТІВ ---
        COVERS_SOURCE = getattr(theme, "COVERS", {})

        for cover_key, config in COVERS_SOURCE.items():
            clean_name = config.get("text", cover_key.replace("_", " ").title())

            # Контейнер для великої інтерактивної картки
            card = tk.Frame(scrollable_frame, bg=self.bg_card, bd=1, highlightthickness=1,
                            highlightbackground=self.border_color, highlightcolor=self.border_color)
            card.pack(fill="x", pady=6, padx=5)

            # Кінематографічне прев'ю (Пропорція під нову висоту обкладинки)
            p_canvas = tk.Canvas(card, width=160, height=48, highlightthickness=0, bg=self.bg_card)
            p_canvas.pack(side="left", padx=12, pady=8)

            if config["type"] == "color":
                p_canvas.configure(bg=config["value"])
            else:
                # Малюємо ультра-плавний градієнт без смуг
                c1, c2 = config["colors"]
                mini_grad = tk.PhotoImage(width=160, height=48)
                color_data = []
                for y in range(48):
                    row_colors = []
                    for x in range(160):
                        ratio = x / 160
                        r = int(int(c1[1:3], 16) + (int(c2[1:3], 16) - int(c1[1:3], 16)) * ratio)
                        g = int(int(c1[3:5], 16) + (int(c2[3:5], 16) - int(c1[3:5], 16)) * ratio)
                        b = int(int(c1[5:7], 16) + (int(c2[5:7], 16) - int(c1[5:7], 16)) * ratio)
                        row_colors.append(f"#{r:02x}{g:02x}{b:02x}")
                    color_data.append(row_colors)
                mini_grad.put(color_data, to=(0, 0, 160, 48))
                self.keep_alive_images[cover_key] = mini_grad  # Надійний захист пам'яті
                p_canvas.create_image(0, 0, image=mini_grad, anchor="nw")

            # Гарний текст назви
            lbl_name = tk.Label(
                card, text=clean_name, font=("Segoe UI", 10, "bold"),
                bg=self.bg_card, fg=self.fg_text, anchor="w"
            )
            lbl_name.pack(side="left", padx=(5, 10), fill="x", expand=True)

            # Наведення мишки (Hover ефект для всієї площі картки)
            def apply_hover_style(c=card, l=lbl_name, p=p_canvas):
                def on_enter(e):
                    c.configure(bg=self.active_bg, highlightbackground=self.fg_text)
                    l.configure(bg=self.active_bg)
                def on_leave(e):
                    c.configure(bg=self.bg_card, highlightbackground=self.border_color)
                    l.configure(bg=self.bg_card)
                c.bind("<Enter>", on_enter); c.bind("<Leave>", on_leave)
                l.bind("<Enter>", on_enter); l.bind("<Leave>", on_leave)
                p.bind("<Enter>", on_enter); p.bind("<Leave>", on_leave)

            apply_hover_style()

            # ФІКС: Правильне замикання (closure) через дефолтний аргумент k=cover_key
            def make_click_callback(k=cover_key):
                return lambda e: self.select_cover(k)

            on_click_action = make_click_callback()
            card.bind("<Button-1>", on_click_action)
            lbl_name.bind("<Button-1>", on_click_action)
            p_canvas.bind("<Button-1>", on_click_action)

        # --- НИЖНЯ ПАНЕЛЬ ДІЙ ---
        footer_frame = tk.Frame(self, bg=self.bg_main)
        footer_frame.pack(fill="x", padx=24, pady=(10, 20))

        btn_build_grad = tk.Button(
            footer_frame, text="🌈  Створити власний градієнт...", font=("Segoe UI", 9, "bold"),
            bg=self.bg_btn_grad, fg=self.fg_btn_grad, activebackground=self.bg_btn_grad, activeforeground=self.fg_btn_grad,
            relief="flat", pady=8, cursor="hand2", command=self.create_custom_gradient_dialog
        )
        btn_build_grad.pack(fill="x", pady=3)

        btn_url_cover = tk.Button(
            footer_frame, text="🌐  Завантажити за URL-посиланням...", font=("Segoe UI", 9, "bold"),
            bg=self.bg_btn_url, fg=self.fg_btn_url, activebackground=self.bg_btn_url, activeforeground=self.fg_btn_url,
            relief="flat", pady=8, cursor="hand2", command=self.add_cover_from_url_dialog
        )
        btn_url_cover.pack(fill="x", pady=3)

        btn_custom = tk.Button(
            footer_frame, text="📂  Обрати файл із комп'ютера...", font=("Segoe UI", 9, "bold"),
            bg=self.bg_btn_file, fg=self.fg_btn_file, activebackground=self.bg_btn_file, activeforeground=self.fg_btn_file,
            relief="flat", pady=8, cursor="hand2", command=self.load_custom_cover_file
        )
        btn_custom.pack(fill="x", pady=3)

    def select_cover(self, name):
        self.on_select_callback(name)
        self.destroy()

    def load_custom_cover_file(self):
        if hasattr(self.master, "load_custom_cover_file"):
            self.destroy()
            self.master.load_custom_cover_file()

    def create_custom_gradient_dialog(self):
        if hasattr(self.master, "create_custom_gradient_dialog"):
            self.destroy()
            self.master.create_custom_gradient_dialog()

    def add_cover_from_url_dialog(self):
        url_window = tk.Toplevel(self)
        url_window.title("Обкладинка за посиланням")
        url_window.geometry("460x170")
        url_window.resizable(False, False)
        url_window.configure(bg=self.bg_main)
        url_window.transient(self)
        url_window.grab_set()

        lbl_prompt = tk.Label(
            url_window, text="🔗 Вставте пряме посилання на зображення (URL):",
            font=("Segoe UI", 10, "bold"), bg=self.bg_main, fg=self.fg_text
        )
        lbl_prompt.pack(anchor="w", padx=25, pady=(20, 5))

        entry_url = tk.Entry(url_window, font=("Segoe UI", 10), bg=self.bg_card, fg=self.fg_text,
                             insertbackground=self.fg_text, relief="solid", bd=1)
        entry_url.pack(fill="x", padx=25, pady=5)
        entry_url.focus_set()

        def paste_clipboard(event=None):
            try:
                clipboard_text = url_window.clipboard_get()
                entry_url.delete(0, tk.END)
                entry_url.insert(0, clipboard_text.strip())
            except Exception:
                pass
            return "break"

        def handle_global_paste(event):
            if event.keycode == 86 or event.char in ['v', 'V', 'м', 'М']:
                return paste_clipboard()

        entry_url.bind("<Control-v>", paste_clipboard)
        entry_url.bind("<Control-V>", paste_clipboard)
        entry_url.bind("<Control-Key-m>", paste_clipboard)
        entry_url.bind("<Control-Key-M>", paste_clipboard)
        entry_url.bind("<Command-v>", paste_clipboard)
        entry_url.bind("<Control-Key>", handle_global_paste)
        entry_url.bind("<Button-3>", paste_clipboard)

        try:
            start_text = url_window.clipboard_get().strip()
            if start_text.startswith("http://") or start_text.startswith("https://"):
                entry_url.insert(0, start_text)
        except Exception:
            pass

        def process_download():
            img_url = entry_url.get().strip()
            if not img_url:
                messagebox.showwarning("Увага", "Посилання не може бути порожнім!")
                return

            url_window.destroy()
            self.destroy()

            loader = tk.Toplevel(self.master)
            loader.title("Зачекайте...")
            loader.geometry("300x100")
            loader.configure(bg=self.bg_main)

            tk.Label(loader, text="📥 Завантаження обкладинки...", font=("Segoe UI", 10, "bold"),
                     bg=self.bg_main, fg=self.fg_text).pack(expand=True)
            loader.update()

            try:
                headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
                response = requests.get(img_url, headers=headers, timeout=12, stream=True)

                if response.status_code != 200:
                    loader.destroy()
                    messagebox.showerror("Помилка", f"Код відповіді сервера: {response.status_code}")
                    return

                content_type = response.headers.get('Content-Type', '')
                file_ext = ".jpg"
                if "png" in content_type: file_ext = ".png"
                elif "webp" in content_type: file_ext = ".webp"

                base_dir = os.path.dirname(os.path.abspath(__file__))
                assets_dir = os.path.join(base_dir, "assets", "covers")
                os.makedirs(assets_dir, exist_ok=True)

                url_hash = hashlib.md5(img_url.encode('utf-8')).hexdigest()
                destination_path = os.path.join(assets_dir, f"net_{url_hash}{file_ext}")

                with open(destination_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk: f.write(chunk)

                loader.destroy()
                self.on_select_callback(destination_path)

            except Exception as err:
                loader.destroy()
                messagebox.showerror("Помилка", f"Не вдалося завантажити:\n{err}")

        btn_submit = tk.Button(
            url_window, text="Завантажити та встановити", font=("Segoe UI", 10, "bold"),
            bg="#E67E22", fg="white", relief="flat", pady=6, command=process_download, cursor="hand2"
        )
        btn_submit.pack(fill="x", padx=25, pady=15)