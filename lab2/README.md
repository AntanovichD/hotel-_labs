# Лаб. 2. DataReader-аналог + хранимая процедура

- `read_guests_row_by_row()` — построчное чтение через `cursor.fetchone()`
  (эквивалент `SqlDataReader.Read()` в ADO.NET).
- `count_guests()` — `SELECT COUNT(*)` (эквивалент `ExecuteScalar`).
- `call_sp_add_guest(...)` — вызов `dbo.sp_AddGuest` с **OUTPUT-параметром**.
  Делается через анонимный T-SQL блок: объявляем `DECLARE @id`, передаём
  его в процедуру как OUTPUT, затем `SELECT @id;`.

## Запуск
```bash
python lab2/main.py
```
