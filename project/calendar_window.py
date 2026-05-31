# calendar_window.py
import tkinter as tk
import calendar
from datetime import datetime


class CalendarWindow(tk.Toplevel):
    def __init__(self, parent, on_date_selected, dark_mode=False):
        super().__init__(parent)
        self.title("Оберіть дату")
        self.geometry("260x280")
        self.resizable(False, False)
        self.transient(parent)  # Вікно поверх головного
        self.grab_set()  # Блокує головне вікно, поки календар відкритий

        self.on_date_selected = on_date_selected
        self.dark_mode = dark_mode

        # Поточна дата для старту
        self.now = datetime.now()
        self.current_year = self.now.year
        self.current_month = self.now.month

        # Налаштування кольорів відповідно до теми
        if self.dark_mode:
            self.bg = "#202020"
            self.fg = "#E3E3E3"
            self.btn_bg = "#2F2F2F"
            self.accent = "#2383E2"
        else:
            self.bg = "#F7F7F5"
            self.fg = "#37352F"
            self.btn_bg = "#EDECE9"
            self.accent = "#2383E2"

        self.configure(bg=self.bg)

        # Панель перемикання місяців
        self.nav_frame = tk.Frame(self, bg=self.bg)
        self.nav_frame.pack(fill=tk.X, pady=10)

        self.btn_prev = tk.Button(self.nav_frame, text="◀", bd=0, bg=self.btn_bg, fg=self.fg, command=self.prev_month,
                                  padx=5)
        self.btn_prev.pack(side=tk.LEFT, padx=10)

        self.lbl_month = tk.Label(self.nav_frame, text="", font=("Segoe UI", 11, "bold"), bg=self.bg, fg=self.fg)
        self.lbl_month.pack(side=tk.LEFT, expand=True)

        self.btn_next = tk.Button(self.nav_frame, text="▶", bd=0, bg=self.btn_bg, fg=self.fg, command=self.next_month,
                                  padx=5)
        self.btn_next.pack(side=tk.RIGHT, padx=10)

        # Дні тижня (заголовки)
        self.days_frame = tk.Frame(self, bg=self.bg)
        self.days_frame.pack(fill=tk.X, padx=10)

        week_days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"]
        for day in week_days:
            lbl = tk.Label(self.days_frame, text=day, font=("Segoe UI", 9, "bold"), width=3, bg=self.bg,
                           fg=self.fg if day not in ["Сб", "Нд"] else "#EB5757")
            lbl.pack(side=tk.LEFT, expand=True)

        # Сітка для кнопок-днів
        self.grid_frame = tk.Frame(self, bg=self.bg)
        self.grid_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.draw_calendar()

    def draw_calendar(self):
        # Очищення старої сітки днів
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        # Назва місяця українською
        months_ua = ["Січень", "Лютий", "Березень", "Квітень", "Травень", "Червень",
                     "Липень", "Серпень", "Вересень", "Жовтень", "Листопад", "Грудень"]
        self.lbl_month.configure(text=f"{months_ua[self.current_month - 1]} {self.current_year}")

        # Матриця днів місяця
        month_calendar = calendar.monthcalendar(self.current_year, self.current_month)

        for row_idx, week in enumerate(month_calendar):
            for col_idx, day in enumerate(week):
                if day == 0:
                    # Пуста клітинка для днів іншого місяця
                    lbl = tk.Label(self.grid_frame, bg=self.bg)
                    lbl.grid(row=row_idx, column=col_idx, sticky="nsew")
                else:
                    # Перевірка чи цей день є "сьогодні"
                    is_today = (day == self.now.day and
                                self.current_month == self.now.month and
                                self.current_year == self.now.year)

                    bg_color = self.accent if is_today else self.btn_bg
                    fg_color = "#FFFFFF" if is_today else self.fg

                    btn = tk.Button(
                        self.grid_frame,
                        text=str(day),
                        bd=0,
                        bg=bg_color,
                        fg=fg_color,
                        font=("Segoe UI", 9, "bold" if is_today else "normal"),
                        command=lambda d=day: self.select_date(d)
                    )
                    btn.grid(row=row_idx, column=col_idx, padx=2, pady=2, sticky="nsew")

        # Налаштування рівномірного розподілу сітки
        for i in range(7):
            self.grid_frame.columnconfigure(i, weight=1)
        for i in range(len(month_calendar)):
            self.grid_frame.rowconfigure(i, weight=1)

    def prev_month(self):
        self.current_month -= 1
        if self.current_month < 1:
            self.current_month = 12
            self.current_year -= 1
        self.draw_calendar()

    def next_month(self):
        self.current_month += 1
        if self.current_month > 12:
            self.current_month = 1
            self.current_year += 1
        self.draw_calendar()

    def select_date(self, day):
        # Повертає дату у форматі DD.MM.YYYY
        formatted_date = f"[{day:02d}.{self.current_month:02d}.{self.current_year}]"
        self.on_date_selected(formatted_date)
        self.destroy()