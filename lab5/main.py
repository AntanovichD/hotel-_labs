"""Лаб. 5. Сортировка / фильтрация / вычисляемый столбец (DataView-аналог).

Источник — JOIN dbo.Rooms × dbo.RoomTypes. Добавляем колонку
price_per_week = base_price * 7 на стороне Python (вычисляемое поле).
"""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyodbc

from common.db import connect, fetch_all_dict  # noqa: E402

COLUMNS = ["room_id", "room_number", "floor", "capacity", "status",
           "type_name", "base_price", "price_per_week"]


def load_rooms_ext() -> list[dict]:
    with connect() as c:
        cur = c.cursor()
        cur.execute(
            """SELECT r.room_id, r.room_number, r.floor, r.capacity, r.status,
                      rt.type_name, rt.base_price
                 FROM dbo.Rooms r
                 JOIN dbo.RoomTypes rt ON rt.type_id = r.type_id""")
        data = fetch_all_dict(cur)
    for d in data:
        d["price_per_week"] = round(float(d["base_price"]) * 7, 2)
    return data


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Гостиница — Лаб. 5 (DataView)")
        self.geometry("1100x720")
        try:
            self.data = load_rooms_ext()
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc))
            self.data = []
        self._build()
        self._refresh_views()

    def _make_grid(self, parent, title: str) -> ttk.Treeview:
        ttk.Label(parent, text=title).pack(anchor="w", padx=8, pady=(8, 2))
        tv = ttk.Treeview(parent, columns=COLUMNS, show="headings", height=8)
        for c in COLUMNS:
            tv.heading(c, text=c); tv.column(c, width=110, anchor="center")
        tv.pack(fill="x", padx=8)
        return tv

    def _build(self) -> None:
        self.tv_floor = self._make_grid(
            self, "DataView 1 — сортировка по этажам, потом по номеру:")
        self.tv_price = self._make_grid(
            self, "DataView 2 — сортировка по убыванию цены:")
        types  = sorted({d["type_name"] for d in self.data})
        states = sorted({d["status"]    for d in self.data})

        frm = ttk.LabelFrame(self, text="Фильтрация (AND по двум полям)")
        frm.pack(fill="x", padx=8, pady=8)
        ttk.Label(frm, text="Тип:").grid(row=0, column=0, padx=4, pady=4, sticky="e")
        self.cmb_type = ttk.Combobox(
            frm, values=["(все)", *types], state="readonly", width=20)
        self.cmb_type.current(0); self.cmb_type.grid(row=0, column=1, padx=4)
        self.cmb_type.bind("<<ComboboxSelected>>", lambda _e: self._apply_filter())

        ttk.Label(frm, text="Статус:").grid(row=0, column=2, padx=4, pady=4, sticky="e")
        self.cmb_status = ttk.Combobox(
            frm, values=["(все)", *states], state="readonly", width=20)
        self.cmb_status.current(0); self.cmb_status.grid(row=0, column=3, padx=4)
        self.cmb_status.bind("<<ComboboxSelected>>", lambda _e: self._apply_filter())

        self.lbl = ttk.Label(frm, text=""); self.lbl.grid(row=0, column=4, padx=12)

        self.tv_filtered = self._make_grid(self, "Отфильтрованный набор:")

    def _refresh_views(self) -> None:
        self._fill(self.tv_floor,
                   sorted(self.data, key=lambda r: (r["floor"], r["room_number"])))
        self._fill(self.tv_price,
                   sorted(self.data, key=lambda r: float(r["base_price"]), reverse=True))
        self._apply_filter()

    def _apply_filter(self) -> None:
        t, s = self.cmb_type.get(), self.cmb_status.get()
        rows = [r for r in self.data
                if (t == "(все)" or r["type_name"] == t)
                and (s == "(все)" or r["status"]    == s)]
        self._fill(self.tv_filtered, rows)
        self.lbl.configure(text=f"записей: {len(rows)}")

    def _fill(self, tv: ttk.Treeview, rows: list[dict]) -> None:
        tv.delete(*tv.get_children())
        for r in rows:
            tv.insert("", "end", values=[r[c] for c in COLUMNS])


if __name__ == "__main__":
    App().mainloop()
