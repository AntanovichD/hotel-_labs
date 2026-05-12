"""Лаб. 10. SQLAlchemy ORM (аналог LINQ + Entity Framework) над HotelDB."""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import func, select

from lab10.models import Guest, RoomType, SessionLocal, Stay  # noqa: E402


# ---- «LINQ»-эквиваленты ----

def avg_price_by_type() -> list[tuple[str, float]]:
    """SELECT type_name, AVG(base_price) ... ; аналог GroupBy в LINQ."""
    with SessionLocal() as s:
        stmt = (select(RoomType.type_name,
                       func.avg(RoomType.base_price).label("avg_price"))
                .group_by(RoomType.type_name)
                .order_by(RoomType.type_name))
        return [(name, float(avg)) for name, avg in s.execute(stmt).all()]


def active_stays_count() -> int:
    with SessionLocal() as s:
        return s.query(Stay).filter(Stay.is_checked_out == False).count()


def guests_by_citizenship(country: str) -> list[Guest]:
    with SessionLocal() as s:
        return s.query(Guest).filter(Guest.citizenship == country)\
                              .order_by(Guest.last_name).all()


# ---- GUI ----

class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Гостиница — Лаб. 10 (SQLAlchemy ORM)")
        self.geometry("900x620")
        self._build()
        self._reload()

    def _build(self) -> None:
        ttk.Label(self, text="Гости (ORM-CRUD + примеры LINQ-запросов)",
                  font=("Segoe UI", 12, "bold")).pack(pady=8)
        cols = ("guest_id", "full_name", "passport_number",
                "phone", "citizenship", "birth_date")
        self.tv = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c in cols:
            self.tv.heading(c, text=c); self.tv.column(c, width=120, anchor="center")
        self.tv.pack(fill="x", padx=10)

        frm = ttk.LabelFrame(self, text="Добавить / изменить гостя")
        frm.pack(fill="x", padx=10, pady=8)
        self.entries: dict[str, ttk.Entry] = {}
        for i, name in enumerate(["last_name", "first_name", "middle_name",
                                  "passport_number", "phone", "citizenship"]):
            ttk.Label(frm, text=name).grid(row=0, column=i * 2, padx=2)
            e = ttk.Entry(frm, width=16); e.grid(row=0, column=i * 2 + 1, padx=2)
            self.entries[name] = e
        self.entries["citizenship"].insert(0, "Беларусь")

        btns = ttk.Frame(self); btns.pack(fill="x", padx=10)
        for text, cmd in [("Добавить", self._add),
                          ("Изменить", self._upd),
                          ("Удалить",  self._del),
                          ("Обновить", self._reload)]:
            ttk.Button(btns, text=text, command=cmd).pack(side="left", padx=2, pady=4)

        side = ttk.LabelFrame(self, text="Сводки (LINQ-аналог)")
        side.pack(fill="both", expand=True, padx=10, pady=8)
        self.txt = tk.Text(side, height=12, font=("Consolas", 10))
        self.txt.pack(fill="both", expand=True)
        ttk.Button(self, text="Пересчитать сводки",
                   command=self._stats).pack(pady=4)

    def _selected(self) -> int | None:
        sel = self.tv.selection()
        if not sel:
            return None
        return int(self.tv.item(sel[0])["values"][0])

    def _add(self) -> None:
        try:
            with SessionLocal() as s:
                g = Guest(
                    last_name=self.entries["last_name"].get().strip(),
                    first_name=self.entries["first_name"].get().strip(),
                    middle_name=self.entries["middle_name"].get().strip() or None,
                    passport_number=self.entries["passport_number"].get().strip(),
                    phone=self.entries["phone"].get().strip() or None,
                    citizenship=self.entries["citizenship"].get().strip() or "Беларусь",
                )
                s.add(g); s.commit()
        except Exception as exc:
            messagebox.showerror("ORM", str(exc)); return
        self._reload()

    def _upd(self) -> None:
        gid = self._selected()
        if gid is None:
            messagebox.showinfo("Выбор", "Выберите гостя"); return
        try:
            with SessionLocal() as s:
                g = s.get(Guest, gid)
                if not g:
                    return
                g.last_name       = self.entries["last_name"].get().strip()       or g.last_name
                g.first_name      = self.entries["first_name"].get().strip()      or g.first_name
                g.middle_name     = self.entries["middle_name"].get().strip()     or g.middle_name
                g.passport_number = self.entries["passport_number"].get().strip() or g.passport_number
                g.phone           = self.entries["phone"].get().strip()           or g.phone
                g.citizenship     = self.entries["citizenship"].get().strip()     or g.citizenship
                s.commit()
        except Exception as exc:
            messagebox.showerror("ORM", str(exc)); return
        self._reload()

    def _del(self) -> None:
        gid = self._selected()
        if gid is None: return
        if not messagebox.askyesno("Удалить?", f"Удалить гостя ID={gid}?"):
            return
        try:
            with SessionLocal() as s:
                g = s.get(Guest, gid)
                if g:
                    s.delete(g); s.commit()
        except Exception as exc:
            messagebox.showerror("ORM", str(exc)); return
        self._reload()

    def _reload(self) -> None:
        try:
            with SessionLocal() as s:
                guests = s.query(Guest).order_by(Guest.last_name).all()
        except Exception as exc:
            messagebox.showerror("ORM", str(exc)); return
        self.tv.delete(*self.tv.get_children())
        for g in guests:
            fn = " ".join(p for p in (g.last_name, g.first_name, g.middle_name) if p)
            self.tv.insert("", "end",
                values=(g.guest_id, fn, g.passport_number,
                        g.phone or "", g.citizenship, g.birth_date or ""))
        self._stats()

    def _stats(self) -> None:
        self.txt.delete("1.0", tk.END)
        try:
            self.txt.insert(tk.END, "Средняя цена по типам номеров:\n")
            for name, avg in avg_price_by_type():
                self.txt.insert(tk.END, f"  {name:<15} {avg:.2f}\n")
            self.txt.insert(tk.END,
                f"\nАктивных заселений (is_checked_out=0): {active_stays_count()}\n")
            bel = guests_by_citizenship("Беларусь")
            self.txt.insert(tk.END,
                f"\nГостей с гражданством Беларусь: {len(bel)}\n")
            for g in bel[:10]:
                self.txt.insert(tk.END,
                    f"  {g.last_name} {g.first_name} — {g.passport_number}\n")
        except Exception as exc:
            self.txt.insert(tk.END, f"\nОшибка: {exc}")


if __name__ == "__main__":
    App().mainloop()
