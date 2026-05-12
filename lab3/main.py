"""Лаб. 3. DataSet / DataAdapter (in-memory) поверх pyodbc."""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyodbc

from common.db import connect, fetch_all_dict  # noqa: E402


# ----------- эмуляция ADO.NET DataTable / DataAdapter -----------------------
class DataTable:
    def __init__(self, name: str, columns: list[str]) -> None:
        self.name = name
        self.columns = columns
        self.rows: list[dict] = []
        self._added:    list[dict] = []
        self._deleted:  list[dict] = []
        self._modified: list[dict] = []

    def load(self, rows: list[dict]) -> None:
        self.rows = list(rows)
        self._added.clear(); self._deleted.clear(); self._modified.clear()

    def add(self, row: dict) -> None:
        self.rows.append(row); self._added.append(row)

    def modify(self, row: dict) -> None:
        if row not in self._added and row not in self._modified:
            self._modified.append(row)

    def remove(self, row: dict) -> None:
        self.rows.remove(row)
        if row in self._added: self._added.remove(row)
        else: self._deleted.append(row)


class DataAdapter:
    def __init__(self, table: str, key: str, columns: list[str]) -> None:
        self.table = table; self.key = key; self.columns = columns

    def fill(self, dt: DataTable) -> None:
        with connect() as c:
            cur = c.cursor()
            cur.execute(
                f"SELECT {self.key}, {', '.join(self.columns)} FROM dbo.{self.table}")
            dt.load(fetch_all_dict(cur))

    def update(self, dt: DataTable) -> None:
        with connect() as c:
            cur = c.cursor()
            for r in dt._deleted:
                cur.execute(f"DELETE FROM dbo.{self.table} WHERE {self.key} = ?",
                            r[self.key])
            for r in dt._modified:
                setc = ", ".join(f"{col} = ?" for col in self.columns)
                cur.execute(
                    f"UPDATE dbo.{self.table} SET {setc} WHERE {self.key} = ?",
                    *[r[c] for c in self.columns], r[self.key])
            for r in dt._added:
                cols = ", ".join(self.columns)
                ph   = ", ".join("?" for _ in self.columns)
                cur.execute(
                    f"INSERT INTO dbo.{self.table} ({cols}) "
                    f"OUTPUT INSERTED.{self.key} VALUES ({ph})",
                    *[r[c] for c in self.columns])
                r[self.key] = cur.fetchone()[0]
            c.commit()
        dt._added.clear(); dt._deleted.clear(); dt._modified.clear()


# ----------- сам интерфейс --------------------------------------------------
ROOM_COLS  = ["room_number", "type_id", "floor", "capacity", "status"]
NOTES_COLS = ["title", "body"]


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Гостиница — Лаб. 3 (DataSet/DataAdapter)")
        self.geometry("1100x650")
        self.adp_rooms = DataAdapter("Rooms", "room_id", ROOM_COLS)
        self.dt_rooms  = DataTable("Rooms", ROOM_COLS)
        # Локальная таблица существует только в памяти.
        self.dt_notes  = DataTable("LocalNotes", NOTES_COLS)
        self._seed_local_notes()
        self._build()
        self._reload()

    def _seed_local_notes(self) -> None:
        for i, (t, b) in enumerate([
            ("Заметка 1", "Проверить наличие мини-баров"),
            ("Заметка 2", "Закупить полотенца"),
            ("Заметка 3", "Запланировать ремонт 301"),
        ], 1):
            self.dt_notes.add({"id": i, "title": t, "body": b})

    def _build(self) -> None:
        # Rooms
        ttk.Label(self, text="dbo.Rooms (через DataAdapter):",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=10, pady=(8, 0))
        self.tv_rooms = ttk.Treeview(
            self, columns=("room_id", *ROOM_COLS), show="headings", height=9)
        for c in ("room_id", *ROOM_COLS):
            self.tv_rooms.heading(c, text=c)
            self.tv_rooms.column(c, width=110, anchor="center")
        self.tv_rooms.pack(fill="x", padx=10, pady=4)
        self.tv_rooms.bind("<<TreeviewSelect>>", self._on_select)

        # форма ввода
        frm = ttk.LabelFrame(self, text="Поля номера")
        frm.pack(fill="x", padx=10, pady=4)
        self.e: dict[str, ttk.Entry | ttk.Combobox] = {}
        for i, c in enumerate(ROOM_COLS):
            ttk.Label(frm, text=c).grid(row=0, column=i * 2, padx=2)
            if c == "status":
                cb = ttk.Combobox(frm, width=12,
                    values=["Свободен", "Занят", "Ремонт"], state="readonly")
                cb.grid(row=0, column=i * 2 + 1, padx=2); self.e[c] = cb
            else:
                en = ttk.Entry(frm, width=12)
                en.grid(row=0, column=i * 2 + 1, padx=2); self.e[c] = en

        btns = ttk.Frame(self); btns.pack(fill="x", padx=10, pady=4)
        for text, cmd in [("Добавить", self._add), ("Изменить", self._upd),
                          ("Удалить", self._del), ("Отменить", self._reload),
                          ("Сохранить", self._save)]:
            ttk.Button(btns, text=text, command=cmd).pack(side="left", padx=2)

        # Локальная таблица
        ttk.Label(self, text="LocalNotes (только в памяти):",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=10, pady=(10, 0))
        self.tv_notes = ttk.Treeview(
            self, columns=("id", *NOTES_COLS), show="headings", height=5)
        for c in ("id", *NOTES_COLS):
            self.tv_notes.heading(c, text=c)
            self.tv_notes.column(c, width=200, anchor="w")
        self.tv_notes.pack(fill="x", padx=10, pady=4)

    # ----------------------------------------------------------------
    def _reload(self) -> None:
        try:
            self.adp_rooms.fill(self.dt_rooms)
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        self._refresh_rooms(); self._refresh_notes()

    def _save(self) -> None:
        try:
            self.adp_rooms.update(self.dt_rooms)
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        messagebox.showinfo("OK", "Изменения по dbo.Rooms сохранены.")
        self._reload()

    def _refresh_rooms(self) -> None:
        self.tv_rooms.delete(*self.tv_rooms.get_children())
        for r in self.dt_rooms.rows:
            self.tv_rooms.insert(
                "", "end", values=(r.get("room_id"), *[r.get(c) for c in ROOM_COLS]))

    def _refresh_notes(self) -> None:
        self.tv_notes.delete(*self.tv_notes.get_children())
        for r in self.dt_notes.rows:
            self.tv_notes.insert("", "end",
                values=(r.get("id"), *[r.get(c) for c in NOTES_COLS]))

    # ----------------------------------------------------------------
    def _read_form(self) -> dict:
        row: dict = {}
        for c in ROOM_COLS:
            v = self.e[c].get().strip()
            row[c] = (int(v) if c in ("type_id", "floor", "capacity") and v else v) or None
        return row

    def _selected(self) -> dict | None:
        sel = self.tv_rooms.selection()
        if not sel: return None
        rid = self.tv_rooms.item(sel[0])["values"][0]
        return next((r for r in self.dt_rooms.rows if r.get("room_id") == rid), None)

    def _on_select(self, _evt) -> None:
        r = self._selected()
        if not r: return
        for c in ROOM_COLS:
            if isinstance(self.e[c], ttk.Combobox):
                self.e[c].set(str(r.get(c) or ""))
            else:
                self.e[c].delete(0, tk.END); self.e[c].insert(0, str(r.get(c) or ""))

    def _add(self) -> None:
        row = self._read_form(); row["room_id"] = None
        self.dt_rooms.add(row); self._refresh_rooms()

    def _upd(self) -> None:
        r = self._selected()
        if not r: return
        for c in ROOM_COLS:
            r[c] = self._read_form()[c]
        self.dt_rooms.modify(r); self._refresh_rooms()

    def _del(self) -> None:
        r = self._selected()
        if not r: return
        self.dt_rooms.remove(r); self._refresh_rooms()


if __name__ == "__main__":
    App().mainloop()
