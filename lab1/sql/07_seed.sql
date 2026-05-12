-- =============================================================
-- 07_seed.sql — Демонстрационные данные
-- =============================================================
USE HotelDB;
GO

INSERT INTO dbo.RoomTypes (type_name, description, base_price) VALUES
    (N'Стандарт',    N'Одноместный номер с удобствами',      60.00),
    (N'Двухместный', N'Двухместный номер с двумя кроватями', 90.00),
    (N'Полулюкс',    N'Улучшенный номер с гостиной',         130.00),
    (N'Люкс',        N'Двухкомнатный номер класса люкс',     220.00);

INSERT INTO dbo.Rooms (room_number, type_id, floor, capacity, status) VALUES
    (N'101', 1, 1, 1, N'Свободен'),
    (N'102', 1, 1, 1, N'Свободен'),
    (N'103', 2, 1, 2, N'Свободен'),
    (N'201', 2, 2, 2, N'Свободен'),
    (N'202', 3, 2, 2, N'Свободен'),
    (N'301', 3, 3, 3, N'Ремонт'),
    (N'401', 4, 4, 4, N'Свободен');

INSERT INTO dbo.Employees (last_name, first_name, position, phone, hire_date) VALUES
    (N'Сидорова', N'Анна',  N'Администратор', N'+375291112233', '2022-01-15'),
    (N'Иванов',   N'Олег',  N'Администратор', N'+375293334455', '2023-03-01'),
    (N'Петрова',  N'Мария', N'Управляющая',   N'+375295556677', '2020-06-10');

INSERT INTO dbo.Services (service_name, price) VALUES
    (N'Завтрак',           12.00),
    (N'Стирка',             8.00),
    (N'Парковка (сутки)',  10.00),
    (N'Мини-бар',          15.00);

INSERT INTO dbo.Guests (last_name, first_name, middle_name,
                        passport_number, phone, citizenship, birth_date) VALUES
    (N'Антонович', N'Дмитрий', N'Сергеевич', N'MP1234567', N'+375291231212', N'Беларусь', '1995-05-12'),
    (N'Ковалёв',   N'Игорь',   N'Петрович',  N'MP7654321', N'+375296543212', N'Беларусь', '1988-09-23'),
    (N'Wagner',    N'Anna',    NULL,         N'C3456789',  N'+491701234567', N'Германия', '1990-02-18');

-- Используем процедуры для демо-заселений
DECLARE @sid INT;
EXEC dbo.sp_CheckInGuest @guest_id = 1, @room_id = 1, @employee_id = 1, @new_stay_id = @sid OUTPUT;
EXEC dbo.sp_CheckInGuest @guest_id = 2, @room_id = 3, @employee_id = 2, @new_stay_id = @sid OUTPUT;

INSERT INTO dbo.StayServices (stay_id, service_id, quantity) VALUES (1, 1, 2), (1, 3, 1), (2, 2, 1);
GO
