"""Лаб. 2. Чтение через cursor (DataReader-аналог) и вызов sp_AddGuest.

GUI:
  • ListBox со всеми гостями (читаем построчно курсором).
  • Метка с общим количеством (ExecuteScalar-эквивалент через COUNT).
  • Форма ввода + кнопка «Добавить» (вызывает хранимую процедуру с OUTPUT-параметром).
"""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyodbc

from common.db import connect  # noqa: E402


def read_guests_row_by_row() -> list[str]:
    """SqlDataReader-аналог: построчное чтение через cursor.fetchone()."""
    items: list[str] = []
    with connect() as c:
        cur = c.cursor()
        cur.execute(
            """SELECT guest_id, last_name, first_name, middle_name,
                      passport_number, phone, citizenship
               FROM dbo.Guests ORDER BY last_name, first_name""")
        while True:
            row = cur.fetchone()
            if row is None:
                break
            fullname = " ".join(p for p in (row.last_name, row.first_name,
                                            row.middle_name) if p)
            items.append(
                f"[{row.guest_id}] {fullname} — паспорт {row.passport_number}, "
                f"тел. {row.phone or '-'} ({row.citizenship})")
    return items


def count_guests() -> int:
    """ExecuteScalar-аналог."""
    with connect() as c:
        return c.cursor().execute("SELECT COUNT(*) FROM dbo.Guests").fetchone()[0]


def call_sp_add_guest(last: str, first: str, passport: str,
                      middle: str | None = None,
                      phone:  str | None = None,
                      citizenship: str = "Беларусь",
                      birth_date: str | None = None) -> int:
    """Вызов хранимой процедуры с OUTPUT-параметром через {CALL ... ?}."""
    with connect() as c:
        cur = c.cursor()
        # Через анонимный T-SQL блок, чтобы получить OUTPUT.
        sql = (
            "DECLARE @id INT; "
            "EXEC dbo.sp_AddGuest "
            "@last_name=?, @first_name=?, @passport_number=?, "
            "@middle_name=?, @phone=?, @citizenship=?, @birth_date=?, "
            "@new_id=@id OUTPUT; "
            "SELECT @id;"
        )
        cur.execute(sql, last, first, passport, middle, phone,
                    citizenship, birth_date)
        new_id = cur.fetchone()[0]
        c.commit()
        return new_id


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Гостиница — Лаб. 2 (DataReader + sp_AddGuest)")
        self.geometry("760x540")
        self._build()
        self._reload()

    def _build(self) -> None:
        ttk.Label(self, text="Гости (чтение DataReader-ом):",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=10, pady=(10, 0))
        self.lst = tk.Listbox(self, height=14, font=("Consolas", 10))
        self.lst.pack(fill="both", expand=True, padx=10, pady=8)

        self.lbl_count = ttk.Label(self, text="")
        self.lbl_count.pack(anchor="w", padx=10)

        frm = ttk.LabelFrame(self, text="Добавление гостя (sp_AddGuest с OUTPUT)")
        frm.pack(fill="x", padx=10, pady=10)

        fields = ["Фамилия", "Имя", "Отчество", "Паспорт",
                  "Телефон", "Гражданство", "Дата рожд. (YYYY-MM-DD)"]
        self.entries: dict[str, ttk.Entry] = {}
        for i, f in enumerate(fields):
            ttk.Label(frm, text=f + ":").grid(row=i // 4, column=(i % 4) * 2,
                                              padx=4, pady=4, sticky="e")
            e = ttk.Entry(frm, width=18)
            e.grid(row=i // 4, column=(i % 4) * 2 + 1, padx=4, pady=4)
            self.entries[f] = e
        self.entries["Гражданство"].insert(0, "Беларусь")

        btns = ttk.Frame(self); btns.pack(fill="x", padx=10, pady=4)
        ttk.Button(btns, text="Добавить", command=self._add).pack(side="left", padx=2)
        ttk.Button(btns, text="Обновить", command=self._reload).pack(side="left", padx=2)

    def _reload(self) -> None:
        try:
            self.lst.delete(0, tk.END)
            for s in read_guests_row_by_row():
                self.lst.insert(tk.END, s)
            self.lbl_count.configure(text=f"Всего гостей: {count_guests()}")
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc))

    def _add(self) -> None:
        try:
            new_id = call_sp_add_guest(
                last=self.entries["Фамилия"].get().strip(),
                first=self.entries["Имя"].get().strip(),
                passport=self.entries["Паспорт"].get().strip(),
                middle=self.entries["Отчество"].get().strip() or None,
                phone=self.entries["Телефон"].get().strip() or None,
                citizenship=self.entries["Гражданство"].get().strip() or "Беларусь",
                birth_date=self.entries["Дата рожд. (YYYY-MM-DD)"].get().strip() or None,
            )
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        messagebox.showinfo("OK", f"Гость добавлен, новый ID = {new_id}")
        self._reload()


if __name__ == "__main__":
    App().mainloop()
