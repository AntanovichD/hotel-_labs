# Лаб. 1. Проектирование БД (MS SQL Server)

База `HotelDB` для гостиничной информационной системы.

## Объекты

| Тип             | Кол-во | Имена |
|-----------------|:-----:|-------|
| Таблицы         | 7     | `RoomTypes`, `Rooms`, `Guests`, `Employees`, `Stays`, `Services`, `StayServices` |
| Представления   | 4     | `vw_CurrentGuests`, `vw_AvailableRooms`, `vw_StayDetails`, `vw_RoomOccupancy` |
| Триггеры        | 4     | `tr_Stays_AfterInsert`, `tr_Stays_AfterCheckOut`, `tr_Stays_PreventDoubleBooking`, `tr_Stays_AfterDelete` |
| Хранимые проц.  | 5     | `sp_AddGuest`, `sp_CheckInGuest`, `sp_CheckOutGuest`, `sp_GetAvailableRooms`, `sp_GetReportByPeriod` |
| UDF             | 4     | `fn_GetGuestFullName`, `fn_DaysCount`, `fn_CalculateStayCost`, `fn_RoomIsAvailable` |

Все таблицы в 3НФ, целостность обеспечивается PK/FK/UNIQUE/CHECK + триггерами.

## Установка

1. Установить **SQL Server** (подойдёт Developer / Express / LocalDB).
2. Установить **ODBC Driver 17/18 for SQL Server**.
3. Скопировать `.env.example` в корне репо в `.env` и подставить параметры
   подключения (по умолчанию используется Windows-авторизация).

## Запуск создания БД

### Вариант А. Через Python
```bash
pip install -r ../requirements.txt
python init_db.py
```
Скрипт по очереди выполняет файлы из `sql/`:
1. `01_create_database.sql` — создаёт `HotelDB`
2. `02_tables.sql` — 7 таблиц с ограничениями
3. `03_views.sql` — 4 представления
4. `04_functions.sql` — 4 функции
5. `05_procedures.sql` — 5 процедур
6. `06_triggers.sql` — 4 триггера
7. `07_seed.sql` — демо-данные

### Вариант Б. Через SSMS
Открыть `sql/run_all.sql`, включить SQLCMD-режим (Query → SQLCMD Mode),
указать значение `:setvar SqlScriptsDir` (путь до `sql/` с завершающим
слэшем) и выполнить.
