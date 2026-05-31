import tkinter as tk
import theme


def setup_editor_tags(text_widget, app_instance):
    """Налаштовує всі теги для редактора та прив'язує події для посилань."""
    # Отримуємо налаштування шрифтів з вашого модуля theme
    # Якщо модуль theme недоступний тут, замініть на фіксовані значення, наприклад: ("Segoe UI", 11)
    import theme
    f_family = theme.FONT_BODY[0]
    f_size = theme.FONT_BODY[1]

    # 1. Налаштування стилів (без заборонених опцій, як-от cursor)
    text_widget.tag_configure("bold", font=(f_family, f_size, "bold"))
    text_widget.tag_configure("italic", font=(f_family, f_size, "italic"))
    text_widget.tag_configure("underline", underline=True)
    text_widget.tag_config("strike", overstrike=True)

    # Wiki-посилання
    text_widget.tag_configure("link", foreground="#2383E2", underline=True)

    text_widget.tag_config("QUOTE", font=("Segoe UI", 11, "italic"), foreground="#555555", lmargin1=20, lmargin2=20)

    # Markdown
    text_widget.tag_configure("H1", font=theme.FONT_H1)
    text_widget.tag_configure("H2", font=theme.FONT_H2)
    text_widget.tag_configure("H3", font=theme.FONT_H3)
    text_widget.tag_configure("date_tag", font=("Segoe UI", 11, "bold"), foreground="#2383E2")
    text_widget.tag_configure("completed", overstrike=True, foreground="#888888")
    text_widget.tag_configure("db_marker", font=("Segoe UI", 11, "bold"), foreground="#A349A4")

    # Прив'язка подій для Wiki-посилань
    text_widget.tag_bind("link", "<Button-1>", app_instance.on_link_click)

    # При наведенні на посилання - курсор рука
    text_widget.tag_bind("link", "<Enter>", lambda e: text_widget.configure(cursor="hand2"))

    # При виході з посилання - повертаємо курсор до стандартного (наприклад, "xterm" для текстового поля)
    text_widget.tag_bind("link", "<Leave>", lambda e: text_widget.configure(cursor="xterm"))


def bind_editor_events(app):
    """Прив'язує всі події до редактора"""
    txt = app.txt_content

    # Гарячі клавіші
    txt.bind("<Control-Shift-X>", app.toggle_strikethrough)
    txt.bind("<KeyRelease>", app.on_key_release)
    txt.bind("<space>", app.check_markdown)
    txt.bind("<Button-1>", app.on_text_click)
    txt.bind("<KeyRelease-slash>", app.trigger_slash_menu)

    # Автозакриття
    pairs = {"(": ")", "{": "}", "[": "]", '"': '"', "'": "'"}
    for open_char, close_char in pairs.items():
        txt.bind(open_char, _auto_close_pair(txt, open_char, close_char))


def _auto_close_pair(txt, open_char, close_char):
    def closure(event):
        txt.insert(tk.INSERT, f"{open_char}{close_char}")
        txt.mark_set(tk.INSERT, "insert-1c")
        return "break"

    return closure