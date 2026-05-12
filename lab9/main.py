"""Лаб. 9. Отчёты: PDF (reportlab), Word (python-docx), TXT.

Источник данных — серверная процедура dbo.sp_GetReportByPeriod (а не SQL в коде).
"""
from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyodbc

from common.db import connect, fetch_all_dict  # noqa: E402


def fetch_stays(date_from: str, date_to: str) -> list[dict]:
    with connect() as c:
        cur = c.cursor()
        cur.execute("EXEC dbo.sp_GetReportByPeriod @date_from = ?, @date_to = ?",
                    date_from, date_to)
        return fetch_all_dict(cur)


# ---- экспортёры ----
def export_txt(rows: list[dict], path: Path, df: str, dt: str) -> None:
    lines = [f"Отчёт: заселения за период {df} — {dt}", ""]
    if not rows:
        lines.append("Записей нет.")
    else:
        hdr = ("ID  Гость                  Номер  Тип            "
               "Заезд              Выезд              Выселен  Сумма")
        lines += [hdr, "-" * len(hdr)]
        for r in rows:
            lines.append(
                f"{r['stay_id']:<4}"
                f"{(r['guest_name'] or '')[:22]:<22} "
                f"{(r['room_number'] or '')[:5]:<5}  "
                f"{(r['type_name']  or '')[:13]:<13}  "
                f"{str(r['check_in_date'])[:19]:<19}  "
                f"{str(r['check_out_date'] or '')[:19]:<19}  "
                f"{'да' if r['is_checked_out'] else 'нет':<7} "
                f"{(r['total_cost'] or 0):.2f}")
        lines += ["", f"Всего заселений: {len(rows)}"]
    path.write_text("\n".join(lines), encoding="utf-8")


def export_pdf(rows: list[dict], path: Path, df: str, dt: str) -> None:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer,
                                    Table, TableStyle)
    doc = SimpleDocTemplate(str(path), pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    story = [Paragraph(f"Отчёт: заселения за период {df} — {dt}", styles["Title"]),
             Spacer(1, 12)]
    if not rows:
        story.append(Paragraph("Записей нет.", styles["Normal"]))
    else:
        data = [["ID", "Гость", "Номер", "Тип", "Заезд", "Выезд", "Выселен", "Сумма"]]
        for r in rows:
            data.append([r["stay_id"], r["guest_name"], r["room_number"],
                         r["type_name"], r["check_in_date"],
                         r["check_out_date"] or "—",
                         "да" if r["is_checked_out"] else "нет",
                         f"{(r['total_cost'] or 0):.2f}"])
        t = Table(data, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID",       (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE",   (0, 0), (-1, -1), 9),
        ]))
        story += [t, Spacer(1, 12),
                  Paragraph(f"Всего заселений: {len(rows)}", styles["Normal"])]
    doc.build(story)


def export_docx(rows: list[dict], path: Path, df: str, dt: str) -> None:
    from docx import Document
    doc = Document()
    doc.add_heading(f"Отчёт: заселения за период {df} — {dt}", level=1)
    if not rows:
        doc.add_paragraph("Записей нет.")
    else:
        t = doc.add_table(rows=1, cols=8); t.style = "Light Grid Accent 1"
        hdr = t.rows[0].cells
        for i, h in enumerate(
                ["ID", "Гость", "Номер", "Тип", "Заезд", "Выезд", "Выселен", "Сумма"]):
            hdr[i].text = h
        for r in rows:
            row = t.add_row().cells
            row[0].text = str(r["stay_id"])
            row[1].text = r["guest_name"]
            row[2].text = r["room_number"]
            row[3].text = r["type_name"]
            row[4].text = str(r["check_in_date"])
            row[5].text = str(r["check_out_date"] or "—")
            row[6].text = "да" if r["is_checked_out"] else "нет"
            row[7].text = f"{(r['total_cost'] or 0):.2f}"
        doc.add_paragraph(f"Всего заселений: {len(rows)}")
    doc.save(str(path))


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Гостиница — Лаб. 9 (отчёты)")
        self.geometry("780x500")
        self._build()

    def _build(self) -> None:
        frm = ttk.LabelFrame(self, text="Параметры отчёта (вызов sp_GetReportByPeriod)")
        frm.pack(fill="x", padx=10, pady=10)

        ttk.Label(frm, text="С (YYYY-MM-DD):").grid(row=0, column=0, padx=4, pady=4, sticky="e")
        self.e_from = ttk.Entry(frm, width=14); self.e_from.insert(0, "2000-01-01")
        self.e_from.grid(row=0, column=1, padx=4)

        ttk.Label(frm, text="По:").grid(row=0, column=2, padx=4, pady=4, sticky="e")
        self.e_to = ttk.Entry(frm, width=14); self.e_to.insert(0, "2099-12-31")
        self.e_to.grid(row=0, column=3, padx=4)

        ttk.Button(frm, text="PDF",  command=lambda: self._save("pdf")
                   ).grid(row=0, column=4, padx=4)
        ttk.Button(frm, text="Word", command=lambda: self._save("docx")
                   ).grid(row=0, column=5, padx=4)
        ttk.Button(frm, text="TXT",  command=lambda: self._save("txt")
                   ).grid(row=0, column=6, padx=4)

        cols = ("stay_id", "guest_name", "room_number", "type_name",
                "check_in_date", "check_out_date", "is_checked_out", "total_cost")
        self.tv = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols:
            self.tv.heading(c, text=c); self.tv.column(c, width=95, anchor="center")
        self.tv.pack(fill="both", expand=True, padx=10, pady=10)
        ttk.Button(self, text="Предпросмотр", command=self._preview).pack(pady=4)

    def _preview(self) -> list[dict]:
        try:
            rows = fetch_stays(self.e_from.get().strip(), self.e_to.get().strip())
        except pyodbc.Error as exc:
            messagebox.showerror("БД", str(exc)); return []
        self.tv.delete(*self.tv.get_children())
        for r in rows:
            self.tv.insert("", "end", values=tuple(r[k] for k in self.tv["columns"]))
        return rows

    def _save(self, fmt: str) -> None:
        rows = self._preview()
        ext  = {"pdf": ".pdf", "docx": ".docx", "txt": ".txt"}[fmt]
        path = filedialog.asksaveasfilename(
            defaultextension=ext,
            filetypes=[(fmt.upper(), f"*{ext}")],
            initialfile=f"stays_report{ext}")
        if not path:
            return
        try:
            target = Path(path)
            if   fmt == "pdf":  export_pdf (rows, target, self.e_from.get(), self.e_to.get())
            elif fmt == "docx": export_docx(rows, target, self.e_from.get(), self.e_to.get())
            else:               export_txt (rows, target, self.e_from.get(), self.e_to.get())
        except Exception as exc:
            messagebox.showerror("Ошибка", str(exc)); return
        messagebox.showinfo("Готово", f"Файл сохранён:\n{path}")


if __name__ == "__main__":
    App().mainloop()
