"""Универсальная форма таблицы — отображение, редактирование, сохранение.
Работает с любой таблицей dbo.* (имя/ключ/колонки задаются параметрами).
"""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pyodbc

from common.db import connect, fetch_all_dict  # noqa: E402


class TableForm(tk.Toplevel):
    def __init__(self, master, title: str, table: str, key: str,
                 columns: list[str]) -> None:
        super().__init__(master)
        self.title(f"Гостиница — {title}")
        self.geometry("960x520")
        self.table, self.key, self.columns = table, key, columns
        self.rows: list[dict] = []
        self._added: list[dict]    = []
        self._deleted: list[dict]  = []
        self._modified: list[dict] = []
        self._build()
        self._reload()

    def _build(self) -> None:
        self.tv = ttk.Treeview(self, columns=(self.key, *self.columns),
                               show="headings")
        for c in (self.key, *self.columns):
            self.tv.heading(c, text=c)
            self.tv.column(c, width=120, anchor="center")
        self.tv.pack(fill="both", expand=True, padx=8, pady=8)
        self.tv.bind("<<TreeviewSelect>>", self._on_select)

        frm = ttk.Frame(self); frm.pack(fill="x", padx=8)
        self.entries: dict[str, ttk.Entry] = {}
        for i, c in enumerate(self.columns):
            ttk.Label(frm, text=c).grid(row=0, column=i * 2, padx=2)
            e = ttk.Entry(frm, width=14)
            e.grid(row=0, column=i * 2 + 1, padx=2)
            self.entries[c] = e

        btns = ttk.Frame(self); btns.pack(fill="x", padx=8, pady=6)
        for text, cmd in [
            ("Добавить",       self._add),
            ("Изменить",       self._update),
            ("Удалить",        self._delete),
            ("Отменить",       self._reload),
            ("Сохранить в БД", self._save),
        ]:
            ttk.Button(btns, text=text, command=cmd).pack(side="left", padx=2)

    # ---- DB I/O ----
    def _reload(self) -> None:
        try:
            with connect() as c:
                cur = c.cursor()
                cur.execute(
                    f"SELECT {self.key}, {', '.join(self.columns)} "
                    f"FROM dbo.{self.table}")
                self.rows = fetch_all_dict(cur)
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        self._added.clear(); self._deleted.clear(); self._modified.clear()
        self._refresh()

    def _save(self) -> None:
        try:
            with connect() as c:
                cur = c.cursor()
                for r in self._deleted:
                    cur.execute(
                        f"DELETE FROM dbo.{self.table} WHERE {self.key} = ?",
                        r[self.key])
                for r in self._modified:
                    setc = ", ".join(f"{col} = ?" for col in self.columns)
                    cur.execute(
                        f"UPDATE dbo.{self.table} SET {setc} "
                        f"WHERE {self.key} = ?",
                        *[r[col] for col in self.columns], r[self.key])
                for r in self._added:
                    cols = ", ".join(self.columns)
                    ph   = ", ".join("?" for _ in self.columns)
                    cur.execute(
                        f"INSERT INTO dbo.{self.table} ({cols}) "
                        f"OUTPUT INSERTED.{self.key} VALUES ({ph})",
                        *[r[col] for col in self.columns])
                    r[self.key] = cur.fetchone()[0]
                c.commit()
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return
        self._reload()
        messagebox.showinfo("OK", "Сохранено.")

    # ---- UI ----
    def _refresh(self) -> None:
        self.tv.delete(*self.tv.get_children())
        for r in self.rows:
            self.tv.insert("", "end",
                values=(r.get(self.key), *[r.get(c) for c in self.columns]))

    def _selected(self) -> dict | None:
        sel = self.tv.selection()
        if not sel:
            return None
        rid = self.tv.item(sel[0])["values"][0]
        return next((r for r in self.rows if r.get(self.key) == rid), None)

    def _on_select(self, _evt) -> None:
        r = self._selected()
        if not r:
            return
        for c in self.columns:
            self.entries[c].delete(0, tk.END)
            self.entries[c].insert(0, str(r.get(c, "") or ""))

    def _read(self, row: dict) -> None:
        for c in self.columns:
            row[c] = self.entries[c].get().strip() or None

    def _add(self) -> None:
        row = {self.key: None}
        self._read(row)
        self.rows.append(row); self._added.append(row); self._refresh()

    def _update(self) -> None:
        r = self._selected()
        if not r:
            messagebox.showinfo("Выбор", "Выберите запись"); return
        self._read(r)
        if r not in self._added and r not in self._modified:
            self._modified.append(r)
        self._refresh()

    def _delete(self) -> None:
        r = self._selected()
        if not r:
            return
        self.rows.remove(r)
        if r in self._added:
            self._added.remove(r)
        else:
            self._deleted.append(r)
        self._refresh()
