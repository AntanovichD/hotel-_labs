"""Лаб. 6. Главная форма проекта + формы для каждой из 7 таблиц HotelDB."""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab6.table_form import TableForm  # noqa: E402


TABLES = [
    ("Типы номеров",     "RoomTypes",
     "type_id", ["type_name", "description", "base_price"]),
    ("Номера",           "Rooms",
     "room_id", ["room_number", "type_id", "floor", "capacity", "status"]),
    ("Гости",            "Guests",
     "guest_id", ["last_name", "first_name", "middle_name",
                  "passport_number", "phone", "citizenship", "birth_date"]),
    ("Сотрудники",       "Employees",
     "employee_id", ["last_name", "first_name", "position", "phone", "hire_date"]),
    ("Заселения",        "Stays",
     "stay_id", ["guest_id", "room_id", "employee_id",
                 "check_in_date", "check_out_date", "is_checked_out", "total_cost"]),
    ("Услуги",           "Services",
     "service_id", ["service_name", "price"]),
    ("Оказанные услуги", "StayServices",
     "stay_service_id", ["stay_id", "service_id", "service_date", "quantity"]),
]


class HubApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Гостиница — Лаб. 6 (главная форма)")
        self.geometry("360x520"); self.resizable(False, False)
        self._opened: dict[str, TableForm] = {}
        self._build()

    def _build(self) -> None:
        ttk.Label(self, text="Гостиница — главная форма",
                  font=("Segoe UI", 14, "bold")).pack(pady=10)
        for title, table, key, cols in TABLES:
            ttk.Button(
                self, text=title, width=32,
                command=lambda t=title, tb=table, k=key, c=cols:
                    self._open(t, tb, k, c)
            ).pack(pady=4)
        ttk.Button(self, text="Выход", width=32, command=self.destroy).pack(pady=12)

    def _open(self, title: str, table: str, key: str, columns: list[str]) -> None:
        win = self._opened.get(table)
        if win is not None and win.winfo_exists():
            win.lift(); win.focus_force(); return
        self._opened[table] = TableForm(self, title, table, key, columns)


if __name__ == "__main__":
    HubApp().mainloop()
