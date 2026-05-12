# Лаб. 3. DataSet / DataAdapter (in-memory) + CRUD

Свои Python-классы, повторяющие поведение `System.Data.DataSet` /
`SqlDataAdapter` из ADO.NET:

- `DataTable` хранит данные в `rows`, дополнительно ведёт списки
  `_added` / `_modified` / `_deleted`.
- `DataAdapter.fill()` загружает строки из `dbo.<Table>` в `DataTable`.
- `DataAdapter.update()` применяет накопленные изменения батчем:
  сначала `DELETE`, затем `UPDATE`, затем `INSERT … OUTPUT INSERTED.<key>`
  (с возвратом сгенерированного `IDENTITY`-ключа).

В форме две таблицы: `dbo.Rooms` (через адаптер) и локальная
`LocalNotes` (создаётся в памяти и в БД не уходит).

## Запуск
```bash
python lab3/main.py
```
