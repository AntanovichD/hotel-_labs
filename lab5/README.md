# Лаб. 5. Сортировка / фильтрация / вычисляемый столбец (DataView-аналог)

Источник — `SELECT … FROM dbo.Rooms JOIN dbo.RoomTypes …`.
В Python добавляется вычисляемая колонка `price_per_week = base_price * 7`.

В форме:
- DataView 1: сортировка по этажу, затем по номеру.
- DataView 2: сортировка по убыванию цены.
- Фильтрация двух полей (`type_name`, `status`) по AND-логике
  через два `Combobox`, `(все)` снимает фильтр.

## Запуск
```bash
python lab5/main.py
```
