import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

DB_PATH = "goods.db"   # ← при необходимости поменяйте путь


# Обертка для запросов
def run_query(query, params=()):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(query, params)
    conn.commit()
    result = cur.fetchall()
    conn.close()
    return result


# Получить список таблиц
def get_tables():
    q = "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
    return [t[0] for t in run_query(q)]


# Получить список колонок таблицы
def get_columns(table):
    q = f"PRAGMA table_info({table})"
    return [col[1] for col in run_query(q)]


# Обновление данных в Treeview
def load_table():
    table = table_box.get()
    if not table:
        return

    columns = get_columns(table)

    tree.delete(*tree.get_children())
    tree["columns"] = columns

    tree.heading("#0", text="", anchor="w")
    tree.column("#0", width=0, stretch=tk.NO)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="center")

    rows = run_query(f"SELECT * FROM {table}")

    for row in rows:
        tree.insert("", "end", values=row)


# Добавление записи
def add_record():
    table = table_box.get()
    columns = get_columns(table)

    values = []
    for col in columns:
        values.append(simple_input(f"Введите значение для {col}:"))

    placeholders = ",".join(["?"] * len(values))
    q = f"INSERT INTO {table} VALUES ({placeholders})"

    run_query(q, values)
    load_table()


# Удаление записи
def delete_record():
    table = table_box.get()
    columns = get_columns(table)

    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Ошибка", "Запись не выбрана")
        return

    row_values = tree.item(selected[0])["values"]

    where_clause = " AND ".join([f"{columns[i]}=?" for i in range(len(columns))])

    q = f"DELETE FROM {table} WHERE {where_clause}"
    run_query(q, row_values)

    load_table()


# Изменение записи
def edit_record():
    table = table_box.get()
    columns = get_columns(table)

    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Ошибка", "Запись не выбрана")
        return

    old_values = tree.item(selected[0])["values"]
    new_values = []

    for i, col in enumerate(columns):
        new_val = simple_input(f"{col} (старое значение {old_values[i]}):")
        if new_val.strip() == "":
            new_val = old_values[i]
        new_values.append(new_val)

    set_clause = ", ".join([f"{columns[i]}=?" for i in range(len(columns))])
    where_clause = " AND ".join([f"{columns[i]}=?" for i in range(len(columns))])

    q = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
    run_query(q, new_values + old_values)

    load_table()


# Простое окно ввода текста
def simple_input(prompt):
    win = tk.Toplevel()
    win.title("Ввод данных")

    tk.Label(win, text=prompt).pack(padx=10, pady=5)
    entry = tk.Entry(win, width=40)
    entry.pack(padx=10, pady=5)

    result = []

    def submit():
        result.append(entry.get())
        win.destroy()

    tk.Button(win, text="OK", command=submit).pack(pady=10)

    win.wait_window()
    return result[0] if result else ""


# ---------- UI ----------
root = tk.Tk()
root.title("SQLite GUI (Select / Add / Edit / Delete)")

frame = tk.Frame(root)
frame.pack(padx=10, pady=10)

tk.Label(frame, text="Выберите таблицу:").grid(row=0, column=0)

table_box = ttk.Combobox(frame, values=get_tables(), width=30)
table_box.grid(row=0, column=1)

tk.Button(frame, text="Загрузить", command=load_table).grid(row=0, column=2, padx=5)

tree = ttk.Treeview(root, show="headings")
tree.pack(fill="both", expand=True, padx=10, pady=10)

btn_frame = tk.Frame(root)
btn_frame.pack(pady=5)

tk.Button(btn_frame, text="Добавить", width=15, command=add_record).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Изменить", width=15, command=edit_record).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Удалить", width=15, command=delete_record).grid(row=0, column=2, padx=5)

root.mainloop()
