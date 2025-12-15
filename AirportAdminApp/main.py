import tkinter as tk
from tkinter import messagebox
from db import DB
from config import DB_CONFIG
from app import AirportAdminApp
# main.py
if __name__ == '__main__':
    try:
        db = DB(DB_CONFIG)
    except Exception as e:
        tk.messagebox.showerror('DB Connection Error', f'Не удалось подключиться к БД: {e}')
        raise

    app = AirportAdminApp(db)
    app.mainloop()