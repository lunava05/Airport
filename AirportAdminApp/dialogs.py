import tkinter as tk
from tkinter import ttk
import ttkbootstrap as tb
from tkinter import messagebox
# dialogs.py
class RowEditDialog(tk.Toplevel):
    def __init__(self, parent, title, columns, initial=None):
        super().__init__(parent)
        self.title('Редактирование записи')
        self.columns = []
        self.values = []
        self.result = False
        frm = ttk.Frame(self)
        frm.pack(padx=10, pady=10)
        self.entries = {}
        for i, col in enumerate(columns):
            ttk.Label(frm, text=col).grid(row=i, column=0, sticky='w', padx=4, pady=2)
            ent = ttk.Entry(frm, width=50)
            ent.grid(row=i, column=1, pady=2)
            if initial and col in initial:
                ent.insert(0, str(initial[col]))
            self.entries[col] = ent
        btns = ttk.Frame(self)
        btns.pack(pady=8)
        ttk.Button(btns, text='ОК', command=self.on_ok).pack(side='left', padx=6)
        ttk.Button(btns, text='Отмена', command=self.on_cancel).pack(side='left')

    def on_ok(self):
        self.columns = []
        self.values = []
        for c, ent in self.entries.items():
            val = ent.get().strip()
            if val == '':
                val = None
            self.columns.append(c)
            self.values.append(val)
        self.result = True
        self.destroy()

    def on_cancel(self):
        self.result = False
        self.destroy()

class AirportWithAircraftsDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title('Добавить аэропорт и его самолёты')
        self.result = None
        frm = ttk.Frame(self)
        frm.pack(padx=10, pady=10, fill='x')
        # Поля аэропорта
        ttk.Label(frm, text='Код самолёта (3 символа)').grid(row=0, column=0, sticky='w')
        self.airport_code = ttk.Entry(frm, width=10)
        self.airport_code.grid(row=0, column=1, sticky='w')
        ttk.Label(frm, text='Название аэропорта').grid(row=1, column=0, sticky='w')
        self.airport_name = ttk.Entry(frm, width=50)
        self.airport_name.grid(row=1, column=1, columnspan=3, sticky='w')
        ttk.Label(frm, text='ИНН').grid(row=2, column=0, sticky='w')
        self.inn = ttk.Entry(frm, width=20)
        self.inn.grid(row=2, column=1, sticky='w')
        ttk.Label(frm, text='Адрес').grid(row=3, column=0, sticky='w')
        self.address = ttk.Entry(frm, width=50)
        self.address.grid(row=3, column=1, columnspan=3, sticky='w')
        ttk.Label(frm, text='Телефон').grid(row=4, column=0, sticky='w')
        self.phone = ttk.Entry(frm, width=20)
        self.phone.grid(row=4, column=1, sticky='w')
        ttk.Label(frm, text='Часовой пояс').grid(row=5, column=0, sticky='w')
        self.timezone = ttk.Entry(frm, width=20)
        self.timezone.grid(row=5, column=1, sticky='w')

        ttk.Separator(frm).grid(row=6, columnspan=4, sticky='we', pady=8)
        ttk.Label(frm, text='Самолёты (список)').grid(row=7, column=0, sticky='w')
        self.ac_tree = ttk.Treeview(frm, columns=('code', 'name', 'range', 'capacity'), show='headings', height=6)
        for c in ('code', 'name', 'range', 'capacity'):
            self.ac_tree.heading(c, text=c)
        self.ac_tree.grid(row=8, column=0, columnspan=4)

        ac_ops = ttk.Frame(frm)
        ac_ops.grid(row=9, column=0, columnspan=4, pady=6)
        ttk.Button(ac_ops, text='Добавить самолёт', command=self.add_aircraft).pack(side='left')
        ttk.Button(ac_ops, text='Удалить выбранный', command=self.remove_aircraft).pack(side='left')

        btns = ttk.Frame(frm)
        btns.grid(row=10, column=0, columnspan=4, pady=8)
        ttk.Button(btns, text='Сохранить', command=self.on_save).pack(side='left', padx=6)
        ttk.Button(btns, text='Отмена', command=self.on_cancel).pack(side='left')

    def add_aircraft(self):
        dialog = RowEditDialog(self, 'Добавить самолёт', ['aircraft_code', 'aircraft_name', 'range', 'capacity'])
        self.wait_window(dialog)
        if dialog.result:
            vals = dialog.values
            self.ac_tree.insert('', 'end', values=vals)

    def remove_aircraft(self):
        sel = self.ac_tree.selection()
        for s in sel:
            self.ac_tree.delete(s)

    def on_save(self):
        # Проверка обязательных полей аэропорта
        acode = self.airport_code.get().strip()
        aname = self.airport_name.get().strip()
        if not acode or not aname:
            messagebox.showerror('Error', 'airport_code and airport_name required')
            return
        airport_row = {
            'airport_code': acode,
            'airport_name': aname,
            'inn': self.inn.get().strip() or None,
            'address': self.address.get().strip() or None,
            'phone': self.phone.get().strip() or None,
            'timezone': self.timezone.get().strip() or None
        }
        aircrafts = []
        for iid in self.ac_tree.get_children():
            vals = self.ac_tree.item(iid)['values']
            aircrafts.append({
                'aircraft_code': vals[0],
                'aircraft_name': vals[1],
                'range': int(vals[2]) if vals[2] else None,
                'capacity': int(vals[3]) if vals[3] else None
            })
        self.result = (airport_row, aircrafts)
        self.destroy()

    def on_cancel(self):
        self.result = None
        self.destroy()
