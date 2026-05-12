-- =============================================================
-- 04_functions.sql — 4 пользовательские функции
-- =============================================================
USE HotelDB;
GO

IF OBJECT_ID('dbo.fn_GetGuestFullName',  'FN') IS NOT NULL DROP FUNCTION dbo.fn_GetGuestFullName;
IF OBJECT_ID('dbo.fn_DaysCount',         'FN') IS NOT NULL DROP FUNCTION dbo.fn_DaysCount;
IF OBJECT_ID('dbo.fn_CalculateStayCost', 'FN') IS NOT NULL DROP FUNCTION dbo.fn_CalculateStayCost;
IF OBJECT_ID('dbo.fn_RoomIsAvailable',   'FN') IS NOT NULL DROP FUNCTION dbo.fn_RoomIsAvailable;
GO

-- Полное имя гостя
CREATE FUNCTION dbo.fn_GetGuestFullName (@guest_id INT)
RETURNS NVARCHAR(256)
AS
BEGIN
    DECLARE @res NVARCHAR(256);
    SELECT @res = last_name + N' ' + first_name
                  + ISNULL(N' ' + middle_name, N'')
    FROM dbo.Guests
    WHERE guest_id = @guest_id;
    RETURN @res;
END;
GO

-- Количество суток между двумя датами (минимум 1)
CREATE FUNCTION dbo.fn_DaysCount (@check_in DATETIME2, @check_out DATETIME2)
RETURNS INT
AS
BEGIN
    DECLARE @end DATETIME2 = ISNULL(@check_out, SYSDATETIME());
    DECLARE @d INT = DATEDIFF(DAY, @check_in, @end);
    IF @d < 1 SET @d = 1;
    RETURN @d;
END;
GO

-- Полная стоимость заселения (проживание + услуги)
CREATE FUNCTION dbo.fn_CalculateStayCost (@stay_id INT)
RETURNS DECIMAL(10, 2)
AS
BEGIN
    DECLARE @rooms_cost    DECIMAL(10, 2) = 0;
    DECLARE @services_cost DECIMAL(10, 2) = 0;

    SELECT @rooms_cost = dbo.fn_DaysCount(s.check_in_date, s.check_out_date)
                       * rt.base_price
    FROM dbo.Stays s
    JOIN dbo.Rooms      r  ON r.room_id  = s.room_id
    JOIN dbo.RoomTypes  rt ON rt.type_id = r.type_id
    WHERE s.stay_id = @stay_id;

    SELECT @services_cost = ISNULL(SUM(sv.price * ss.quantity), 0)
    FROM dbo.StayServices ss
    JOIN dbo.Services sv ON sv.service_id = ss.service_id
    WHERE ss.stay_id = @stay_id;

    RETURN ISNULL(@rooms_cost, 0) + @services_cost;
END;
GO

-- Доступен ли номер
CREATE FUNCTION dbo.fn_RoomIsAvailable (@room_id INT)
RETURNS BIT
AS
BEGIN
    DECLARE @s NVARCHAR(16);
    SELECT @s = status FROM dbo.Rooms WHERE room_id = @room_id;
    RETURN CASE WHEN @s = N'Свободен' THEN CAST(1 AS BIT) ELSE CAST(0 AS BIT) END;
END;
GO
