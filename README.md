# Hotel-DB Labs — Гостиница (вариант 5) · **MS SQL Server**

Лабораторные работы по дисциплине «Технологии баз данных».
Предметная область № 5 — «Гостиница: информационная система учёта
заселения и освобождения номеров».

Стек: **MS SQL Server** + **Python 3.10+** (`pyodbc`, `tkinter`,
`SQLAlchemy` для Лаб. 10, `reportlab` / `python-docx` для Лаб. 9).

## Структура

```
hotel-_labs/
├── common/              общий модуль БД (pyodbc + .env)
├── lab1/                T-SQL: схема, view, function, procedure, trigger, seed
├── lab2/                cursor.fetchone (DataReader) + sp_AddGuest с OUTPUT
├── lab3/                in-memory DataSet/DataAdapter + CRUD
├── lab4/                связанные таблицы RoomTypes ↔ Rooms (CRUD с отменой)
├── lab5/                сортировка / фильтрация / вычисляемый столбец
├── lab6/                главная форма + универсальная TableForm
├── lab7/                навигация по записям + ComboBox→Treeview
├── lab8/                справочники + автоматическое обновление главной
├── lab9/                отчёты PDF / Word / TXT через sp_GetReportByPeriod
├── lab10/               SQLAlchemy ORM (аналог LINQ + Entity Framework)
├── .env.example         образец параметров подключения
└── requirements.txt     базовая зависимость (pyodbc)
```

## Подготовка окружения

1. **SQL Server** (Developer / Express / LocalDB).
2. **ODBC Driver 17 (или 18) for SQL Server**:
   https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server.
3. **Python 3.10+**, доступ к `pip`.
4. Скопировать `.env.example` → `.env` и подставить значения
   (`MSSQL_SERVER`, при необходимости `MSSQL_USER` / `MSSQL_PASSWORD`).

## Установка зависимостей

```bash
pip install -r requirements.txt        # pyodbc (нужен всем лабам)
pip install -r lab9/requirements.txt   # reportlab + python-docx (для отчётов)
pip install -r lab10/requirements.txt  # sqlalchemy (для ORM)
```

## Запуск

```bash
# 1. Создание базы данных HotelDB (выполнить один раз).
python lab1/init_db.py

# 2. Любая лаба с GUI:
python lab2/main.py
python lab3/main.py
…
python lab10/main.py
```

## Объекты БД

| Тип             | Кол-во | Имена |
|-----------------|:-----:|-------|
| Таблицы         | 7     | `RoomTypes`, `Rooms`, `Guests`, `Employees`, `Stays`, `Services`, `StayServices` |
| Представления   | 4     | `vw_CurrentGuests`, `vw_AvailableRooms`, `vw_StayDetails`, `vw_RoomOccupancy` |
| Триггеры        | 4     | `tr_Stays_AfterInsert`, `tr_Stays_AfterCheckOut`, `tr_Stays_PreventDoubleBooking`, `tr_Stays_AfterDelete` |
| Хранимые проц.  | 5     | `sp_AddGuest`, `sp_CheckInGuest`, `sp_CheckOutGuest`, `sp_GetAvailableRooms`, `sp_GetReportByPeriod` |
| UDF             | 4     | `fn_GetGuestFullName`, `fn_DaysCount`, `fn_CalculateStayCost`, `fn_RoomIsAvailable` |
