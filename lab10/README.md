# Лаб. 10. LINQ + Entity Framework (Python-эквивалент: SQLAlchemy ORM)

- `models.py` — модели ORM для всех 7 таблиц `HotelDB`, диалект
  `mssql+pyodbc`. URL подключения собирается из тех же переменных
  окружения, что и `common/db.py`.
- `main.py` — Tkinter-форма с CRUD для гостей через ORM + панель
  сводок (аналог LINQ-запросов): средние цены по типам номеров,
  кол-во активных заселений, фильтр гостей по гражданству.

## Зависимости
```bash
pip install -r lab10/requirements.txt
```

## Запуск
```bash
python lab10/main.py
```
