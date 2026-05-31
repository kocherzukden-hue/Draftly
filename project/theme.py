# theme.py
# --- СВІТЛА ТЕМА ---
LIGHT_BG_MAIN = "#FFFFFF"
LIGHT_BG_SIDEBAR = "#F7F7F5"
LIGHT_TEXT_MAIN = "#37352F"
LIGHT_TEXT_MUTED = "#7C7B77"
LIGHT_BORDER_COLOR = "#EDECE9"

# --- ТЕМНА ТЕМА (В стилі Notion Dark) ---
DARK_BG_MAIN = "#191919"         # Глибокий темний для редактора
DARK_BG_SIDEBAR = "#202020"      # Трохи світліший темний для бічної панелі
DARK_TEXT_MAIN = "#E3E3E3"       # Світло-сірий текст (не ріже очі)
DARK_TEXT_MUTED = "#8A8A8A"     # Другорядний текст
DARK_BORDER_COLOR = "#2F2F2F"    # Межі кнопок та ліній

# --- ЗАГАЛЬНІ КОЛЬОРИ ---
ACCENT_COLOR = "#2383E2"
COLOR_DELETE = "#EB5757"

# ШРИФТИ
FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_BODY = ("Segoe UI", 12, "normal")
FONT_SIDEBAR = ("Segoe UI", 11, "normal")

FONT_H1 = ("Segoe UI", 20, "bold")
FONT_H2 = ("Segoe UI", 16, "bold")
FONT_H3 = ("Segoe UI", 13, "bold")
FONT_TODO_COMPLETED = ("Segoe UI", 12, "overstrike")
CALENDAR_SELECTED = "#2383E2"  # Колір виділеної дати в календарі

# Пресети для обкладинок сторінок (Page Covers)
COVERS = {
    "Ніжно-сірий": {"type": "color", "value": "#E1E1E0"},
    "Пастельний синій": {"type": "color", "value": "#E8F4FE"},
    "Мускусний зелений": {"type": "color", "value": "#EDF3EC"},
    "Захід сонця (Градієнт)": {"type": "gradient", "colors": ("#FF512F", "#DD2476")},
    "Океан (Градієнт)": {"type": "gradient", "colors": ("#1A2980", "#26D0CE")},
    "Космічний (Градієнт)": {"type": "gradient", "colors": ("#03001e", "#7303c0")},
    "Аврора (Градієнт)": {"type": "gradient", "colors": ("#11998e", "#38ef7d")},
}

DEFAULT_COVER = "Ніжно-сірий"

# Додайте це в theme.py
FONT_FAMILY = "Segoe UI" # або той, який ви використовуєте
FONT_SIZE_BODY = 11

# theme.py (продовження)

THEMES = {
    "light": {
        "bg_editor": "#FFFFFF",
        "bg_main": LIGHT_BG_MAIN,
        "bg_sidebar": LIGHT_BG_SIDEBAR,
        "bg_input": "#FFFFFF",      # Додайте це
        "bg_button": "#F0F0F0",
        "text_main": LIGHT_TEXT_MAIN,
        "text_muted": LIGHT_TEXT_MUTED,
        "border": LIGHT_BORDER_COLOR,
        "accent": ACCENT_COLOR,
        "cursor": "black",          # Додайте це
        "tree": "default",          # Додайте це
        "font_body": FONT_BODY,
        "font_title": FONT_TITLE,
        "font_sidebar": FONT_SIDEBAR
    },
    "dark": {
        "bg_editor": "#2F2F2F",
        "bg_main": DARK_BG_MAIN,
        "bg_sidebar": DARK_BG_SIDEBAR,
        "bg_input": "#262626",      # Додайте це
        "bg_button": "#2A2A2A",
        "text_main": DARK_TEXT_MAIN,
        "text_muted": DARK_TEXT_MUTED,
        "border": DARK_BORDER_COLOR,
        "accent": ACCENT_COLOR,
        "cursor": "white",          # Додайте це
        "tree": "clam",             # Додайте це
        "font_body": FONT_BODY,
        "font_title": FONT_TITLE,
        "font_sidebar": FONT_SIDEBAR
    }
}