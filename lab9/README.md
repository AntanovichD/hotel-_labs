# Лаб. 9. Отчёты (PDF / Word / TXT)

Источник данных — серверная процедура `dbo.sp_GetReportByPeriod`
(SQL целиком на стороне SQL Server).

Форма принимает диапазон дат, по «Предпросмотр» показывает результат в
Treeview, по кнопкам PDF/Word/TXT экспортирует отчёт.

## Зависимости
```bash
pip install -r lab9/requirements.txt
```

(`reportlab` — PDF, `python-docx` — Word; TXT — стандартная библиотека.)

## Запуск
```bash
python lab9/main.py
```
