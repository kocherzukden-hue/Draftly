import tkinter as tk

def create_toolbar_btn(parent, text, command, config):
    """Створює кнопку для тулбару на основі конфігурації"""
    return tk.Button(
        parent, text=text, command=command,
        bg=config["bg"],
        fg=config["fg"],
        activebackground=config["activebackground"],
        activeforeground=config["activeforeground"],
        relief=config["relief"],
        font=config["font"],
        bd=config["bd"],
        pady=config["pady"],
        padx=config["padx"]
    )