import tkinter as tk
from tkinter import messagebox, simpledialog,ttk
from datetime import datetime
import ttkbootstrap as tb
from translate import rus_to_eng_col, eng_to_rus_col

# reports.py
class ReportFilterDialog(simpledialog.Dialog):
    """Диалог фильтров и сортировки для отчетов"""
    def __init__(self, parent, table, columns, title="Настройка отчета"):
        self.table = table
        self.columns = columns  # список русских названий столбцов
        self.filter_conditions = []  # [(field_rus, op, value)]
        self.sort_field = ''
        self.sort_order = 'ASC'
        super().__init__(parent, title=title)

    def body(self, frame):
        # Фильтры
        tk.Label(frame, text="Фильтры").grid(row=0, column=0, columnspan=3, pady=5)

        self.filter_field_cb = ttk.Combobox(frame, values=self.columns, state='readonly')
        self.filter_field_cb.grid(row=1, column=0, padx=5)
        self.filter_op_cb = ttk.Combobox(frame, values=["=", ">", "<", "LIKE", "ILIKE"], state='readonly')
        self.filter_op_cb.grid(row=1, column=1, padx=5)
        self.filter_value_entry = tk.Entry(frame)
        self.filter_value_entry.grid(row=1, column=2, padx=5)

        self.add_btn = tk.Button(frame, text="Добавить фильтр", command=self.add_filter)
        self.add_btn.grid(row=1, column=3, padx=5)

        self.filter_listbox = tk.Listbox(frame, height=5)
        self.filter_listbox.grid(row=2, column=0, columnspan=4, sticky='we', pady=5)

        # Сортировка
        tk.Label(frame, text="Сортировка").grid(row=3, column=0, columnspan=4, pady=5)
        self.sort_field_cb = ttk.Combobox(frame, values=self.columns, state='readonly')
        self.sort_field_cb.grid(row=4, column=0, padx=5)
        self.sort_order_cb = ttk.Combobox(frame, values=["По возрастанию", "По убыванию"], state='readonly')
        self.sort_order_cb.grid(row=4, column=1, padx=5)
        self.sort_order_cb.set("По возрастанию")

    def add_filter(self):
        field = self.filter_field_cb.get()
        op = self.filter_op_cb.get()
        value = self.filter_value_entry.get()
        if field and op and value:
            self.filter_conditions.append((field, op, value))
            self.filter_listbox.insert('end', f"{field} {op} {value}")
            self.filter_value_entry.delete(0, 'end')

    def apply(self):
        self.sort_field = self.sort_field_cb.get()
        self.sort_order = "DESC" if self.sort_order_cb.get() == "По убыванию" else "ASC"
        self.result = (self.filter_conditions, self.sort_field, self.sort_order)

class FlightSummaryFilterDialog(ReportFilterDialog):
    """Диалог фильтров + дат для отчёта 'Сводка рейсов по вылету'"""

    def body(self, frame):
        super().body(frame)  # ← создаём все стандартные фильтры и сортировку

        # Блок выбора дат
        row = 6
        tk.Label(frame, text="Диапазон дат вылета").grid(row=row, column=0, columnspan=4, pady=10)

        tk.Label(frame, text="От:").grid(row=row+1, column=0, sticky="e")
        self.date_from_entry = tk.Entry(frame)
        self.date_from_entry.grid(row=row+1, column=1, padx=5)

        tk.Label(frame, text="До:").grid(row=row+1, column=2, sticky="e")
        self.date_to_entry = tk.Entry(frame)
        self.date_to_entry.grid(row=row+1, column=3, padx=5)

    def apply(self):
        # забираем обычные фильтры и сортировку
        super().apply()

        # добавляем даты
        self.date_from = self.date_from_entry.get().strip()
        self.date_to = self.date_to_entry.get().strip()

        # дописываем в result
        self.result = (
            self.filter_conditions,  # старые фильтры
            self.sort_field,
            self.sort_order,
            self.date_from,
            self.date_to
        )


def report_aircrafts_per_airport(self):
    columns = ['Код аэропорта', 'Название аэропорта', 'Количество самолётов', 'Общая вместимость', 'Средняя дальность']

    # Вызываем диалог фильтров и сортировки
    dialog = ReportFilterDialog(self, 'airports', columns)
    if not dialog.result:
        return

    filters, sort_rus, sort_order = dialog.result

    # Формируем WHERE
    where_parts = []
    params = []
    for f_rus, op, val in filters:
        f_eng = rus_to_eng_col('airports', f_rus)
        # Подставляем столбцы таблиц корректно
        if f_eng in ['airport_code', 'airport_name']:
            f_eng = f"a.{f_eng}"
        else:
            f_eng = f"ac.{f_eng}"
        where_parts.append(f"{f_eng} {op} %s")
        params.append(val)
    where_sql = "WHERE " + " AND ".join(where_parts) if where_parts else ''

    # Формируем ORDER BY
    sort_eng = rus_to_eng_col('airports', sort_rus) if sort_rus else ''
    if sort_eng:
        # если сортируем по агрегатной колонке, не добавляем префикс таблицы
        if sort_eng in ['aircraft_count', 'total_capacity', 'avg_range']:
            order_sql = f"ORDER BY {sort_eng} {sort_order}"
        else:
            # обычные поля
            order_sql = f"ORDER BY a.{sort_eng} {sort_order}"
    else:
        order_sql = ''

    # Запрос
    q = f"""
    SELECT a.airport_code, a.airport_name,
           COUNT(ac.aircraft_code) AS aircraft_count,
           SUM(ac.capacity) AS total_capacity,
           AVG(ac.range) AS avg_range
    FROM airports a
    JOIN aircrafts ac ON a.airport_code = ac.airport_code
    {where_sql}
    GROUP BY a.airport_code, a.airport_name
    {order_sql}
    """

    try:
        rows = self.db.query(q, params, fetch=True)
    except Exception as e:
        messagebox.showerror('Ошибка', str(e))
        return

    ReportWindow(
        self,
        'Самолёты по аэропортам',
        ['Код аэропорта', 'Название аэропорта', 'Количество самолётов', 'Общая вместимость', 'Средняя дальность'],
        rows
    )


def report_routes_summary(self):
    # --- русские названия столбцов ---
    rus_columns = [
        "Код аэропорта вылета",
        "Название аэропорта вылета",
        "Код маршрута",
        "Время полета",
        "Время вылета"
    ]

    # отображение рус -> SQL
    col_map = {
        "Код аэропорта вылета": "dep.airport_code",
        "Название аэропорта вылета": "dep.airport_name",
        "Код маршрута": "r.route_code",
        "Время полета": "r.flight_hours",
        "Время вылета": "r.departure_time"
    }

    # диалог
    dlg = FlightSummaryFilterDialog(
        parent=self,
        table="routes",
        columns=rus_columns,
        title="Сводка рейсов — фильтры и сортировка"
    )
    if dlg.result is None:
        return

    filter_conditions, sort_field_rus, sort_order, date_from, date_to = dlg.result

    # Основной запрос — вывод ВСЕХ рейсов
    sql_main = """
    SELECT
        r.route_code,
        dep.airport_code AS departure_airport,
        dep.airport_name AS departure_name,
        r.flight_hours,
        r.departure_time
    FROM routes r
    JOIN airports dep ON r.departure_airport_code = dep.airport_code
    WHERE 1=1
    """

    params_main = []

    # --- фильтры ---
    for field_rus, op, val in filter_conditions:
        field_eng = col_map.get(field_rus)
        if field_eng:
            sql_main += f" AND {field_eng} {op} %s"
            params_main.append(val)

    # --- диапазон дат ---
    if date_from:
        sql_main += " AND r.departure_time::date >= %s"
        params_main.append(date_from)

    if date_to:
        sql_main += " AND r.departure_time::date <= %s"
        params_main.append(date_to)

    # --- сортировка ---
    if sort_field_rus:
        sort_eng = col_map[sort_field_rus]
        sql_main += f" ORDER BY {sort_eng} {sort_order}"

    # Выполняем основной запрос
    try:
        rows_main = self.db.query(sql_main, params_main, fetch=True)
    except Exception as e:
        messagebox.showerror("Ошибка БД", str(e))
        return

    # 2. Агрегация (итоговая статистика)
    sql_agg = f"""
    SELECT
        COUNT(*) AS total_routes,
        AVG(flight_hours) AS avg_flight_hours
    FROM (
        {sql_main.replace(" ORDER BY " + col_map.get(sort_field_rus, ""), "")}
    ) AS sub
    """

    try:
        agg = self.db.query(sql_agg, params_main, fetch=True)
    except Exception as e:
        messagebox.showerror("Ошибка БД", str(e))
        return

    total_routes = agg[0][0]
    avg_hours = agg[0][1]

    # 3. Отображение результата
    res_window = ReportWindow(
        self,
        "Сводка рейсов",
        [
            "Код маршрута",
            "Код аэропорта вылета",
            "Название аэропорта",
            "Время полёта",
            "Дата/время вылета"
        ],
        rows_main
    )

    # Добавляем итоговый блок под таблицу
    res_window.add_summary_block(
        [
            f"Общее количество рейсов: {total_routes}",
            f"Среднее время полета: {round(avg_hours, 2) if avg_hours else '—'} часов"
        ]
    )


def report_staff_by_airport_position(self):
    # возможные поля сортировки и фильтров
    columns_rus = [
        'Код аэропорта',
        'Название аэропорта',
        'Должность',
        'Количество сотрудников',
        'Сумма мин. зарплат',
        'Сумма макс. зарплат'
    ]

    dialog = ReportFilterDialog(self, 'staff', columns_rus, title="Параметры отчёта: персонал")
    if not dialog.result:
        return

    filters, sort_rus, sort_order = dialog.result

    col_map = {
        'Код аэропорта': 'a.airport_code',
        'Название аэропорта': 'a.airport_name',
        'Должность': 'p.position_name',
        'Количество сотрудников': 'staff_count',
        'Сумма мин. зарплат': 'sum_salary_min',
        'Сумма макс. зарплат': 'sum_salary_max'
    }

    # WHERE блок
    where_parts = []
    params = []

    for f_rus, op, val in filters:
        f_eng = col_map.get(f_rus)
        if not f_eng:
            continue
        where_parts.append(f"{f_eng} {op} %s")
        params.append(val)

    where_sql = "WHERE " + " AND ".join(where_parts) if where_parts else ""

    # ORDER BY
    sort_eng = col_map.get(sort_rus, "")
    order_sql = f"ORDER BY {sort_eng} {sort_order}" if sort_eng else ""

    q = f"""
    SELECT a.airport_code,
           a.airport_name,
           p.position_name,
           COUNT(s.person_inn) AS staff_count,
           SUM(p.salary_min) AS sum_salary_min,
           SUM(p.salary_max) AS sum_salary_max
    FROM staff s
    JOIN airports a ON s.airport_code = a.airport_code
    LEFT JOIN positions p ON s.position_code = p.position_code
    {where_sql}
    GROUP BY a.airport_code, a.airport_name, p.position_name
    {order_sql}
    """

    try:
        rows = self.db.query(q, params, fetch=True)
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))
        return

    ReportWindow(
        self,
        'Персонал по аэропорту и должности',
        ['Код аэропорта', 'Название аэропорта', 'Должность', 'Количество сотрудников',
         'Сумма мин. зарплат', 'Сумма макс. зарплат'],
        rows
    )

class ReportWindow(tk.Toplevel):
    def __init__(self, parent, title, columns, rows):
        super().__init__(parent)
        self.title(title)
        self.geometry('900x500')

        # --------- ТАБЛИЦА ----------
        self.tree = tb.Treeview(self, columns=columns, show='headings')
        self.tree.pack(fill='both', expand=True)

        for c in columns:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=150, anchor='w')

        for r in rows:
            self.tree.insert('', 'end', values=r)

        # --------- ФРЕЙМ ДЛЯ ИТОГОВ (ПОКА ПУСТОЙ) ----------
        self.summary_frame = tk.Frame(self)
        self.summary_frame.pack(fill='x', pady=10)

        # --------- КНОПКА ЗАКРЫТЬ ----------
        tb.Button(self, text='Закрыть', command=self.destroy).pack(pady=6)

    # ---------- МЕТОД ДОБАВЛЕНИЯ ИТОГОВ ----------
    def add_summary_block(self, lines):
        # Очистим старые элементы (если были)
        for w in self.summary_frame.winfo_children():
            w.destroy()

        title = tk.Label(self.summary_frame, text="ИТОГИ", font=("Arial", 12, "bold"))
        title.pack(anchor='w', padx=5)

        for line in lines:
            lbl = tk.Label(self.summary_frame, text=line, font=("Arial", 11))
            lbl.pack(anchor='w', padx=10)
