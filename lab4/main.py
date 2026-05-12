"""Лаб. 4. Связанные таблицы dbo.RoomTypes ↔ dbo.Rooms.

Иерархия (родитель → потомки) в Treeview, полный CRUD по потомкам с
кнопками отмены и пакетным сохранением через два DataAdapter.
"""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyodbc

from common.db import connect, fetch_all_dict  # noqa: E402

TYPES_COLS = ["type_name", "description", "base_price"]
ROOMS_COLS = ["room_number", "type_id", "floor", "capacity", "status"]


class DataTable:
    def __init__(self, columns: list[str]) -> None:
        self.columns = columns
        self.rows: list[dict] = []
        self._added: list[dict]    = []
        self._deleted: list[dict]  = []
        self._modified: list[dict] = []

    def load(self, rows: list[dict]) -> None:
        self.rows = list(rows)
        self._added.clear(); self._deleted.clear(); self._modified.clear()


class DataAdapter:
    def __init__(self, table: str, key: str, columns: list[str]) -> None:
        self.table = table; self.key = key; self.columns = columns

    def fill(self, dt: DataTable) -> None:
        with connect() as c:
            cur = c.cursor()
            cur.execute(f"SELECT {self.key}, {', '.join(self.columns)} "
                        f"FROM dbo.{self.table}")
            dt.load(fetch_all_dict(cur))

    def update(self, dt: DataTable, conn: pyodbc.Connection) -> None:
        cur = conn.cursor()
        for r in dt._deleted:
            cur.execute(f"DELETE FROM dbo.{self.table} WHERE {self.key} = ?",
                        r[self.key])
        for r in dt._modified:
            setc = ", ".join(f"{c} = ?" for c in self.columns)
            cur.execute(f"UPDATE dbo.{self.table} SET {setc} WHERE {self.key} = ?",
                        *[r[c] for c in self.columns], r[self.key])
        for r in dt._added:
            cols = ", ".join(self.columns); ph = ", ".join("?" for _ in self.columns)
            cur.execute(
                f"INSERT INTO dbo.{self.table} ({cols}) "
                f"OUTPUT INSERTED.{self.key} VALUES ({ph})",
                *[r[c] for c in self.columns])
            r[self.key] = cur.fetchone()[0]
        dt._added.clear(); dt._deleted.clear(); dt._modified.clear()


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Гостиница — Лаб. 4 (связанные таблицы)")
        self.geometry("1120x720")
        self.adp_t = DataAdapter("RoomTypes", "type_id",  TYPES_COLS)
        self.adp_r = DataAdapter("Rooms",     "room_id",  ROOMS_COLS)
        self.dt_t  = DataTable(TYPES_COLS)
        self.dt_r  = DataTable(ROOMS_COLS)
        self._build()
        self._reload()

    def _build(self) -> None:
        ttk.Label(self, text="Тип номера → его номера",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=10, pady=8)
        self.tree = ttk.Treeview(
            self, columns=("info",), show="tree headings", height=18)
        self.tree.heading("#0", text="Тип / номер")
        self.tree.heading("info", text="Описание / детали")
        self.tree.column("#0", width=300); self.tree.column("info", width=600)
        self.tree.pack(fill="both", expand=True, padx=10, pady=4)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        frm = ttk.LabelFrame(self, text="Поля номера (дочерняя таблица)")
        frm.pack(fill="x", padx=10, pady=4)
        self.e: dict[str, ttk.Entry | ttk.Combobox] = {}
        for i, c in enumerate(ROOMS_COLS):
            ttk.Label(frm, text=c).grid(row=0, column=i * 2, padx=2)
            if c == "status":
                cb = ttk.Combobox(frm, width=12, state="readonly",
                                   values=["Свободен", "Занят", "Ремонт"])
                cb.grid(row=0, column=i * 2 + 1, padx=2); self.e[c] = cb
            else:
                en = ttk.Entry(frm, width=14)
                en.grid(row=0, column=i * 2 + 1, padx=2); self.e[c] = en

        btns = ttk.Frame(self); btns.pack(fill="x", padx=10, pady=6)
        actions = [("Добавить номер", self._add),
                   ("Изменить",       self._upd),
                   ("Удалить",        self._del),
                   ("Отменить все",   self._reload),
                   ("Сохранить",      self._save)]
        for text, cmd in actions:
            ttk.Button(btns, text=text, command=cmd).pack(side="left", padx=2)

    # ----------------------------------------------------------------
    def _reload(self) -> None:
        try:
            self.adp_t.fill(self.dt_t)
            self.adp_r.fill(self.dt_r)
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        self._refresh()

    def _save(self) -> None:
        try:
            with connect() as c:
                self.adp_t.update(self.dt_t, c)
                self.adp_r.update(self.dt_r, c)
                c.commit()
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        messagebox.showinfo("OK", "Сохранено.")
        self._reload()

    def _refresh(self) -> None:
        self.tree.delete(*self.tree.get_children())
        for t in self.dt_t.rows:
            tid = self.tree.insert(
                "", "end",
                text=f"[{t['type_id']}] {t['type_name']}",
                values=(f"{t['description'] or ''} (цена {t['base_price']})",))
            for r in [x for x in self.dt_r.rows if x.get("type_id") == t["type_id"]]:
                self.tree.insert(
                    tid, "end",
                    text=f"   № {r['room_number']}",
                    values=(f"эт. {r['floor']}, мест {r['capacity']}, {r['status']}",))

    def _selected_room(self) -> dict | None:
        sel = self.tree.selection()
        if not sel: return None
        item = self.tree.item(sel[0])
        text = item["text"].strip()
        if not text.startswith("№"):
            return None
        room_number = text.split(maxsplit=1)[1]
        return next((r for r in self.dt_r.rows
                     if str(r.get("room_number")) == room_number), None)

    def _on_select(self, _evt) -> None:
        r = self._selected_room()
        if not r: return
        for c in ROOMS_COLS:
            if isinstance(self.e[c], ttk.Combobox):
                self.e[c].set(str(r.get(c) or ""))
            else:
                self.e[c].delete(0, tk.END); self.e[c].insert(0, str(r.get(c) or ""))

    def _read(self) -> dict:
        d = {}
        for c in ROOMS_COLS:
            v = self.e[c].get().strip()
            d[c] = (int(v) if c in ("type_id", "floor", "capacity") and v else v) or None
        return d

    def _add(self) -> None:
        row = self._read(); row["room_id"] = None
        self.dt_r.rows.append(row); self.dt_r._added.append(row); self._refresh()

    def _upd(self) -> None:
        r = self._selected_room()
        if not r:
            messagebox.showinfo("Выбор", "Выберите номер в дереве"); return
        new = self._read()
        for c in ROOMS_COLS:
            r[c] = new[c]
        if r not in self.dt_r._added and r not in self.dt_r._modified:
            self.dt_r._modified.append(r)
        self._refresh()

    def _del(self) -> None:
        r = self._selected_room()
        if not r: return
        self.dt_r.rows.remove(r)
        if r in self.dt_r._added: self.dt_r._added.remove(r)
        else: self.dt_r._deleted.append(r)
        self._refresh()


if __name__ == "__main__":
    App().mainloop()
