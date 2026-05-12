"""Лаб. 7. Навигация по записям + связанные таблицы (ComboBox + Treeview)."""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyodbc

from common.db import connect, fetch_all_dict  # noqa: E402


class StaysNavigator(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Гостиница — Лаб. 7 (навигация + связанные таблицы)")
        self.geometry("980x720")
        self.stays: list[dict] = []
        self.index = -1
        self._build()
        self._reload_stays()
        self._load_types_and_rooms()

    def _build(self) -> None:
        top = ttk.LabelFrame(self, text="Навигация: заселения (vw_StayDetails)")
        top.pack(fill="x", padx=10, pady=8)

        bar = ttk.Frame(top); bar.pack(fill="x", pady=4)
        for text, cmd in [("|◀", self._first), ("◀", self._prev),
                          ("▶", self._next), ("▶|", self._last)]:
            ttk.Button(bar, text=text, width=4, command=cmd).pack(side="left", padx=2)
        self.lbl_pos = ttk.Label(bar, text=""); self.lbl_pos.pack(side="left", padx=8)
        ttk.Button(bar, text="Обновить", command=self._reload_stays).pack(side="right", padx=2)

        info = ttk.Frame(top); info.pack(fill="x", pady=4)
        self.var = {k: tk.StringVar() for k in
                    ["stay_id", "guest_name", "room_number", "type_name",
                     "check_in_date", "check_out_date",
                     "is_checked_out", "total_cost"]}
        labels = {
            "stay_id":        "ID заселения:",
            "guest_name":     "Гость:",
            "room_number":    "Номер:",
            "type_name":      "Тип номера:",
            "check_in_date":  "Дата заселения:",
            "check_out_date": "Дата выселения:",
            "is_checked_out": "Выселен:",
            "total_cost":     "Стоимость:",
        }
        for i, (k, l) in enumerate(labels.items()):
            r, col = divmod(i, 2)
            ttk.Label(info, text=l).grid(row=r, column=col * 2, padx=4, pady=2, sticky="e")
            ttk.Label(info, textvariable=self.var[k], font=("Segoe UI", 10, "bold")
                      ).grid(row=r, column=col * 2 + 1, padx=4, pady=2, sticky="w")

        bot = ttk.LabelFrame(self, text="Связанные таблицы: тип номера → номера этого типа")
        bot.pack(fill="both", expand=True, padx=10, pady=8)
        sel = ttk.Frame(bot); sel.pack(fill="x", pady=4)
        ttk.Label(sel, text="Тип номера:").pack(side="left", padx=4)
        self.cmb_type = ttk.Combobox(sel, state="readonly", width=30)
        self.cmb_type.pack(side="left", padx=4)
        self.cmb_type.bind("<<ComboboxSelected>>", self._on_type_change)

        self.tv_rooms = ttk.Treeview(
            bot, columns=("room_id", "room_number", "floor", "capacity", "status"),
            show="headings", height=14)
        for c in ("room_id", "room_number", "floor", "capacity", "status"):
            self.tv_rooms.heading(c, text=c); self.tv_rooms.column(c, width=100, anchor="center")
        self.tv_rooms.pack(fill="both", expand=True, padx=4, pady=4)

    # ---- источники ----
    def _reload_stays(self) -> None:
        try:
            with connect() as c:
                cur = c.cursor()
                cur.execute("SELECT * FROM dbo.vw_StayDetails ORDER BY check_in_date")
                self.stays = fetch_all_dict(cur)
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        self.index = 0 if self.stays else -1
        self._show_current()

    def _show_current(self) -> None:
        if self.index < 0 or not self.stays:
            for v in self.var.values():
                v.set("")
            self.lbl_pos.configure(text="нет записей"); return
        r = self.stays[self.index]
        for k in self.var:
            self.var[k].set(str(r.get(k) if r.get(k) is not None else ""))
        self.lbl_pos.configure(text=f"запись {self.index + 1} из {len(self.stays)}")

    def _first(self): self.index = 0; self._show_current()
    def _prev(self):
        if self.index > 0: self.index -= 1; self._show_current()
    def _next(self):
        if self.index < len(self.stays) - 1: self.index += 1; self._show_current()
    def _last(self): self.index = len(self.stays) - 1; self._show_current()

    def _load_types_and_rooms(self) -> None:
        try:
            with connect() as c:
                cur = c.cursor()
                cur.execute("SELECT type_id, type_name FROM dbo.RoomTypes ORDER BY type_name")
                self.types_data = fetch_all_dict(cur)
                cur.execute("SELECT room_id, room_number, type_id, floor, capacity, status FROM dbo.Rooms")
                self.rooms_data = fetch_all_dict(cur)
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        self.cmb_type["values"] = ["(все)"] + [t["type_name"] for t in self.types_data]
        self.cmb_type.current(0)
        self._on_type_change()

    def _on_type_change(self, _evt=None) -> None:
        choice = self.cmb_type.get()
        if choice == "(все)":
            rows = self.rooms_data
        else:
            tid = next((t["type_id"] for t in self.types_data
                        if t["type_name"] == choice), None)
            rows = [r for r in self.rooms_data if r["type_id"] == tid]
        self.tv_rooms.delete(*self.tv_rooms.get_children())
        for r in rows:
            self.tv_rooms.insert("", "end",
                values=(r["room_id"], r["room_number"], r["floor"],
                        r["capacity"], r["status"]))


if __name__ == "__main__":
    StaysNavigator().mainloop()
