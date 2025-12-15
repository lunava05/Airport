import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import ttkbootstrap as tb
from ttkbootstrap.constants import *

from config import TABLE_TITLES, COLUMN_TITLES
from db import DB
from dialogs import RowEditDialog, AirportWithAircraftsDialog
from reports import *
from translate import *
# app.py
class AirportAdminApp(tb.Window):
    def __init__(self, db):
        super().__init__(themename="litera")
        self.title('Администрирование аэропорта')
        self.geometry('1500x800')
        self.db = db

        # Слева: список таблиц и отчетов
        left_frame = tb.Frame(self, width=260)
        left_frame.pack(side='left', fill='y', padx=10, pady=10)

        tb.Label(left_frame, text='Таблицы', font=('Arial', 12, 'bold')).pack(pady=8)
        self.table_list = tk.Listbox(left_frame, exportselection=False, height=15)
        self.table_list.pack(fill='y', expand=True)

        self.table_key_map = []  # список, чтобы по индексу узнать ключ таблицы
        for t in ['airports', 'aircrafts', 'positions', 'crews', 'services', 'staff', 'routes', 'transit_routes']:
            self.table_list.insert('end', TABLE_TITLES[t])  # показываем русское название
            self.table_key_map.append(t)
        self.table_list.bind('<<ListboxSelect>>', self.on_table_select)

        tb.Separator(left_frame).pack(fill='x', pady=6)
        tb.Label(left_frame, text='Отчёты', font=('Arial', 12, 'bold')).pack(pady=8)
        rpt_frame = tb.Frame(left_frame)
        rpt_frame.pack(fill='x')
        tb.Button(rpt_frame, text='Самолёты по аэропортам',bootstyle=PRIMARY, command=lambda: report_aircrafts_per_airport(self)).pack(fill='x', pady=2)
        tb.Button(rpt_frame, text='Сводка рейсов (по вылету)',bootstyle=PRIMARY, command=lambda: report_routes_summary(self)).pack(fill='x', pady=2)
        tb.Button(rpt_frame, text='Персонал по аэропорту и вылету',bootstyle=PRIMARY, command=lambda: report_staff_by_airport_position(self)).pack(fill='x', pady=2)

        tb.Separator(left_frame).pack(fill='x', pady=6)
        tb.Button(left_frame, text='Добавить аэропорт + самолёты (1:M)', bootstyle=SUCCESS, command=self.form_airport_with_aircrafts).pack(fill='x', pady=4)

        # Справа: работа с таблицей
        right_frame = tb.Frame(self)
        right_frame.pack(side='left', fill='both', expand=True, padx=10, pady=10)

        # --- Поиск ---
        top_ops = tb.Frame(right_frame)
        top_ops.pack(fill='x')
        tb.Label(top_ops, text='Поле поиска:').pack(side='left', padx=4)
        self.search_field = ttk.Combobox(top_ops, width=20, state='readonly')
        self.search_field.pack(side='left')
        tb.Label(top_ops, text='Значение:').pack(side='left', padx=4)
        self.search_value = tb.Entry(top_ops, width=20)
        self.search_value.pack(side='left')

        tb.Button(top_ops, text='Поиск', bootstyle=INFO, command=self.on_search).pack(side='left', padx=6)
        tb.Button(top_ops, text='Сброс', bootstyle=SECONDARY, command=self.on_clear).pack(side='left')

        tb.Label(top_ops, text='Сортировать по:').pack(side='left', padx=6)
        self.sort_field = ttk.Combobox(top_ops, width=18, state='readonly')
        self.sort_field.pack(side='left')
        # Направление сортировки
        self.sort_order = ttk.Combobox(top_ops, width=12, state='readonly',
                                       values=["По возрастанию", "По убыванию"])
        self.sort_order.pack(side='left')
        self.sort_order.set("По возрастанию")  # значение по умолчанию

        # ---  Панель Фильтрации ---
        filter_frame = tb.Frame(right_frame)
        filter_frame.pack(fill='x', pady=(8,4))

        tb.Label(filter_frame, text='Поле:').pack(side='left', padx=4)
        # Combobox для полей (будет заполнен в load_table)
        self.filter_field = ttk.Combobox(filter_frame, width=18, state='readonly')
        self.filter_field.pack(side='left')

        tb.Label(filter_frame, text='Оператор:').pack(side='left', padx=4)
        self.filter_op = ttk.Combobox(filter_frame, width=10, values=["=", ">", "<", "LIKE", "ILIKE", "BETWEEN"], state='readonly')
        self.filter_op.pack(side='left')

        tb.Label(filter_frame, text='Значение:').pack(side='left', padx=4)
        self.filter_value = tb.Entry(filter_frame, width=25)
        self.filter_value.pack(side='left')

        tb.Button(filter_frame, text='Добавить условие', bootstyle=INFO, command=self.add_filter_condition).pack(side='left', padx=6)
        tb.Button(filter_frame, text='Применить фильтр', bootstyle=SUCCESS, command=self.apply_filters).pack(side='left')
        tb.Button(filter_frame, text='Сброс фильтров', bootstyle=SECONDARY, command=self.clear_filters).pack(side='left', padx=6)

        # Список условий под панелью
        self.filter_list = tk.Listbox(right_frame, height=4)
        self.filter_list.pack(fill='x', padx=5, pady=(2,8))

        # Хранилище условий фильтрации (список кортежей (field_eng, op, value))
        self.filter_conditions = []

        # Отображение таблицы
        self.tree = tb.Treeview(right_frame, show='headings', bootstyle=INFO)
        self.tree.pack(fill='both', expand=True, pady=10)

        bottom_ops = tb.Frame(right_frame)
        bottom_ops.pack(fill='x', pady=5)
        tb.Button(bottom_ops, text='первый', bootstyle=SECONDARY, command=lambda: self.navigate('first')).pack(side='left')
        tb.Button(bottom_ops, text='Предыдущий', bootstyle=SECONDARY, command=lambda: self.navigate('prev')).pack(side='left')
        tb.Button(bottom_ops, text='Следующий', bootstyle=SECONDARY, command=lambda: self.navigate('next')).pack(side='left')
        tb.Button(bottom_ops, text='Последний', bootstyle=SECONDARY, command=lambda: self.navigate('last')).pack(side='left')

        tb.Button(bottom_ops, text='Добавить', bootstyle=SUCCESS, command=self.on_add).pack(side='right') #padx=5
        tb.Button(bottom_ops, text='Изменить', bootstyle=WARNING, command=self.on_edit).pack(side='right')   #padx=5
        tb.Button(bottom_ops, text='Удалить', bootstyle=DANGER, command=self.on_delete).pack(side='right')

        # Состояния
        self.current_table = None
        self.rows = []
        self.current_index = 0
        self.pk_col = None

    # ---------------------- Операции с таблицей ----------------------
    def on_table_select(self, event=None):
        sel = self.table_list.curselection()
        if not sel:
            return
        table = self.table_key_map[sel[0]]   # достаём реальный ключ таблицы
        # при переключении таблицы сбрасываем фильтры
        self.title(f"Администрирование аэропорта — {TABLE_TITLES.get(table, table)}")
        self.clear_filters()
        self.search_field.set('')
        self.search_value.delete(0, 'end')
        self.sort_field.set('')
        self.sort_order.set("По возрастанию")
        self.load_table(table)

    # Запрос для первой загрузки
    def build_select_query(self, table, search_field=None, search_value=None, sort_field=None):
        # Конвертация рус → англ
        if search_field:
            search_field = rus_to_eng_col(table, search_field.strip())
        if sort_field:
            sort_field = rus_to_eng_col(table, sort_field.strip())

        where = ''
        params = []
        if search_field and search_value:
            where = f"WHERE {search_field} ILIKE %s"
            params.append('%' + search_value + '%')

        order = ''
        if sort_field:
            order = f"ORDER BY {sort_field}"

        q = f"SELECT * FROM {table}"
        return q, params

    def load_table(self, table):
        self.current_table = table
        cols = self.db.fetch_columns(table) # получаем столбцы
        col_names = [c for c, t in cols]
        self.tree.delete(*self.tree.get_children()) #удаляем старую таблицу
        self.tree['columns'] = col_names # добавляем столбцы
        for c in col_names:
            rus_name = eng_to_rus_col(table, c)  #переводим и задаем параметры для вывода
            self.tree.heading(c, text=rus_name)
            self.tree.column(c, width=140, anchor='w')

        # заполняем список полей поиска сортировки и фильтра русскими названиями
        rus_names = [eng_to_rus_col(table, c) for c in col_names]

        try:
            # Поля фильтра
            self.filter_field['values'] = rus_names

            # Поля поиска
            self.search_field['values'] = rus_names

            # Поля сортировки
            self.sort_field['values'] = rus_names
        except Exception:
            pass

        q, params = self.build_select_query(table, self.search_field.get().strip() or None, self.search_value.get().strip() or None, self.sort_field.get().strip() or None)
        try:
            rows = self.db.query(q, params, fetch=True)
        except Exception as e:
            messagebox.showerror('Error', str(e))
            return
        if rows is None:
            rows = []
        for r in rows:
            self.tree.insert('', 'end', values=r)
        self.rows = rows
        self.current_index = 0
        self.pk_col = col_names[0] if col_names else None

    def on_search(self):
        if not self.current_table:
            messagebox.showinfo('Info', 'Выберите таблицу сначала')
            return

        field_rus = self.search_field.get().strip()
        value = self.search_value.get().strip()

        q = f"SELECT * FROM {self.current_table}"
        params = []

        # Если есть поле и значение
        if field_rus and value:
            field_eng = rus_to_eng_col(self.current_table, field_rus)

            # Получаем тип поля из БД
            columns_info = self.db.fetch_columns(self.current_table)
            col_type = None

            for col_name, data_type in columns_info:
                if col_name == field_eng:
                    col_type = data_type
                    break

            # Если это числовое поле → сравнение через "="
            numeric_types = ["integer", "bigint", "smallint", "numeric", "real", "double precision"]

            if col_type in numeric_types:
                q += f" WHERE {field_eng} = %s"
                params.append(value)  # НЕ добавляем %..%
            else:
                # текстовое поле → ILIKE
                q += f" WHERE {field_eng} ILIKE %s"
                params.append(f"%{value}%")

        # Сортировка
        sort_text = self.sort_field.get().strip()
        if sort_text:
            sort_eng = rus_to_eng_col(self.current_table, sort_text)
            direction = "DESC" if self.sort_order.get() == "По убыванию" else "ASC"
            q += f" ORDER BY {sort_eng} {direction}"

        try:
            rows = self.db.query(q, params, fetch=True)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return

        # Обновление таблицы
        self.tree.delete(*self.tree.get_children())
        for r in rows or []:
            self.tree.insert('', 'end', values=r)

        self.rows = rows
        self.current_index = 0

    def on_clear(self):
        """Сброс поиска и сортировки"""
        self.search_field.set('')
        self.search_value.delete(0, 'end')
        self.sort_field.set('')
        self.sort_order.set("По возрастанию")  # обязательно вернуть значение по умолчанию
        if self.current_table:
            self.load_table(self.current_table)

    # навигация в таблице
    def navigate(self, direction):
        n = len(self.tree.get_children())
        if n == 0:
            return
        if direction == 'first':
            idx = 0
        elif direction == 'last':
            idx = n - 1
        else:
            sel = self.tree.selection()
            if not sel:
                idx = 0
            else:
                all_ids = self.tree.get_children()
                cur = all_ids.index(sel[0])
                if direction == 'next':
                    idx = min(n - 1, cur + 1)
                else:
                    idx = max(0, cur - 1)
        iid = self.tree.get_children()[idx]
        self.tree.selection_set(iid)
        self.tree.see(iid)

    def on_add(self):
        if not self.current_table:
            messagebox.showinfo('Info', 'Выберите таблицу для добавления')
            return
        cols = self.db.fetch_columns(self.current_table)
        col_names = [c for c, _ in cols]
        dialog = RowEditDialog(self, f'Add to {self.current_table}', col_names)
        self.wait_window(dialog)
        if dialog.result:
            try:
                self.db.insert(self.current_table, dialog.columns, dialog.values)
                messagebox.showinfo('OK', 'Запись добавлена')
                self.load_table(self.current_table)
            except Exception as e:
                messagebox.showerror('Error', str(e))

    def on_edit(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo('Info', 'Выберите запись для редактирования')
            return
        vals = self.tree.item(sel[0])['values']
        cols = self.tree['columns']
        col_names = list(cols)
        # диалог предварительного заполнения текущими значениями
        dialog = RowEditDialog(self, f'Edit {self.current_table}', col_names, initial=dict(zip(col_names, vals)))
        self.wait_window(dialog)
        if dialog.result:
            # найти pk
            pk_col = self.pk_col
            pk_value = dict(zip(col_names, vals))[pk_col]
            try:
                self.db.update(self.current_table, pk_col, pk_value, dialog.columns, dialog.values)
                messagebox.showinfo('OK', 'Запись обновлена')
                self.load_table(self.current_table)
            except Exception as e:
                messagebox.showerror('Error', str(e))

    def on_delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo('Info', 'Выберите запись для удаления')
            return
        vals = self.tree.item(sel[0])['values']
        cols = self.tree['columns']
        pk_col = self.pk_col
        pk_value = dict(zip(cols, vals))[pk_col]
        if messagebox.askyesno('Confirm', 'Удалить выбранную запись?'):
            try:
                self.db.delete(self.current_table, pk_col, pk_value)
                messagebox.showinfo('OK', 'Запись удалена')
                self.load_table(self.current_table)
            except Exception as e:
                messagebox.showerror('Error', str(e))

    # ---------------------- Методы фильтрации ----------------------
    def add_filter_condition(self):
        field_rus = self.filter_field.get().strip()
        op = self.filter_op.get().strip()
        value = self.filter_value.get().strip()

        if not field_rus or not op or not value:
            messagebox.showwarning("Ошибка", "Заполните поле, оператор и значение")
            return

        # переводим рус → англ
        field_eng = rus_to_eng_col(self.current_table, field_rus)

        # сохраняем
        self.filter_conditions.append((field_eng, op, value))

        # отображаем
        self.filter_list.insert('end', f"{field_rus} {op} {value}")

        # очищаем ввод значения
        self.filter_value.delete(0, 'end')

    def apply_filters(self):
        if not self.current_table:
            messagebox.showinfo('Info', 'Выберите таблицу сначала')
            return

        where_parts = []
        params = []

        for field, op, val in self.filter_conditions:
            val_upper = val.strip().upper()
            # Специальная обработка None
            if val_upper == "NONE":
                where_parts.append(f"{field} IS NULL")
            elif op == "BETWEEN":
                try:
                    a, b = val.split(',')
                    where_parts.append(f"{field} BETWEEN %s AND %s")
                    params.extend([a.strip(), b.strip()])
                except Exception:
                    messagebox.showerror("Ошибка", "Для BETWEEN используйте формат: A,B")
                    return
            else:
                where_parts.append(f"{field} {op} %s")
                if op in ["LIKE", "ILIKE"]:
                    params.append(f"%{val}%")
                else:
                    params.append(val)

        where_sql = ""
        if where_parts:
            where_sql = "WHERE " + " AND ".join(where_parts)

        # сортировка из поля sort_field (если пользователь там ввёл русское имя — конвертируем)
        sort_clause = ""
        sort_text = self.sort_field.get().strip()
        if sort_text:
            sort_eng = rus_to_eng_col(self.current_table, sort_text)
            # направление сортировки
            order = self.sort_order.get()
            if order == "По убыванию":
                direction = "DESC"
            else:
                direction = "ASC"
            sort_clause = f" ORDER BY {sort_eng} {direction}"

        q = f"SELECT * FROM {self.current_table} {where_sql} {sort_clause}"

        try:
            rows = self.db.query(q, params, fetch=True)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return

        # обновляем таблицу
        self.tree.delete(*self.tree.get_children())
        if rows is None:
            rows = []
        for r in rows:
            self.tree.insert('', 'end', values=r)
        self.rows = rows
        self.current_index = 0

    def clear_filters(self):
        self.filter_conditions.clear()
        self.filter_list.delete(0, 'end')
        # сбрасываем поля ввода фильтра
        try:
            self.filter_field.set('')
            self.filter_op.set('')
        except Exception:
            pass
        # перезагрузим таблицу в исходном виде
        if self.current_table:
            self.load_table(self.current_table)

    # ---------------------- Добавление аэропорта и самолетов 1:M  ----------------------
    def form_airport_with_aircrafts(self):
        dialog = AirportWithAircraftsDialog(self)
        self.wait_window(dialog)
        if dialog.result:
            airport_data, aircrafts_list = dialog.result
            try:
                # добавляем аэропорт
                cols = list(airport_data.keys())
                vals = list(airport_data.values())
                self.db.insert('airports', cols, vals)
                # добавляем самолеты
                for ac in aircrafts_list:
                    ac_row = ac.copy()
                    ac_row['airport_code'] = airport_data['airport_code']
                    self.db.insert('aircrafts', list(ac_row.keys()), list(ac_row.values()))
                messagebox.showinfo('OK', 'Аэропорт и самолеты добавлены')
            except Exception as e:
                messagebox.showerror('Error', str(e))
