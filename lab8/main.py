"""Лаб. 8. Справочники + обновление главной формы."""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyodbc

from common.db import connect, fetch_all_dict  # noqa: E402
from lab6.table_form import TableForm  # noqa: E402


class MainForm(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Гостиница — Лаб. 8 (главная форма + справочники)")
        self.geometry("900x540")
        self._build()
        self.refresh()

    def _build(self) -> None:
        top = ttk.Frame(self); top.pack(fill="x", padx=10, pady=8)
        ttk.Label(top, text="Актуальные номера и их статус",
                  font=("Segoe UI", 13, "bold")).pack(side="left")
        ttk.Button(top, text="Справочник типов",
                   command=self._open_room_types).pack(side="right", padx=4)
        ttk.Button(top, text="Справочник услуг",
                   command=self._open_services).pack(side="right", padx=4)
        ttk.Button(top, text="Обновить", command=self.refresh).pack(side="right", padx=4)

        cols = ("room_number", "type_name", "base_price",
                "floor", "capacity", "status")
        self.tv = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols:
            self.tv.heading(c, text=c); self.tv.column(c, width=140, anchor="center")
        self.tv.pack(fill="both", expand=True, padx=10, pady=8)
        self.lbl = ttk.Label(self, text="")
        self.lbl.pack(anchor="w", padx=10, pady=(0, 8))

    def _open_room_types(self) -> None:
        f = TableForm(self, "Типы номеров", "RoomTypes", "type_id",
                      ["type_name", "description", "base_price"])
        f.protocol("WM_DELETE_WINDOW", lambda w=f: (w.destroy(), self.refresh()))

    def _open_services(self) -> None:
        f = TableForm(self, "Услуги", "Services", "service_id",
                      ["service_name", "price"])
        f.protocol("WM_DELETE_WINDOW", lambda w=f: (w.destroy(), self.refresh()))

    def refresh(self) -> None:
        try:
            with connect() as c:
                cur = c.cursor()
                cur.execute(
                    """SELECT r.room_number, rt.type_name, rt.base_price,
                              r.floor, r.capacity, r.status
                         FROM dbo.Rooms r
                         JOIN dbo.RoomTypes rt ON rt.type_id = r.type_id
                        ORDER BY r.room_number""")
                rows = fetch_all_dict(cur)
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        self.tv.delete(*self.tv.get_children())
        for r in rows:
            self.tv.insert("", "end", values=tuple(
                r[c] for c in ("room_number", "type_name", "base_price",
                               "floor", "capacity", "status")))
        self.lbl.configure(text=f"Записей: {len(rows)}")


if __name__ == "__main__":
    MainForm().mainloop()
