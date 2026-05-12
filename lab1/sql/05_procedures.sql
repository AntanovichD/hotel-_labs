-- =============================================================
-- 05_procedures.sql — 5 хранимых процедур
-- =============================================================
USE HotelDB;
GO

IF OBJECT_ID('dbo.sp_AddGuest',          'P') IS NOT NULL DROP PROCEDURE dbo.sp_AddGuest;
IF OBJECT_ID('dbo.sp_CheckInGuest',      'P') IS NOT NULL DROP PROCEDURE dbo.sp_CheckInGuest;
IF OBJECT_ID('dbo.sp_CheckOutGuest',     'P') IS NOT NULL DROP PROCEDURE dbo.sp_CheckOutGuest;
IF OBJECT_ID('dbo.sp_GetAvailableRooms', 'P') IS NOT NULL DROP PROCEDURE dbo.sp_GetAvailableRooms;
IF OBJECT_ID('dbo.sp_GetReportByPeriod', 'P') IS NOT NULL DROP PROCEDURE dbo.sp_GetReportByPeriod;
GO

-- Добавление гостя с возвратом нового ID
CREATE PROCEDURE dbo.sp_AddGuest
    @last_name        NVARCHAR(64),
    @first_name       NVARCHAR(64),
    @passport_number  NVARCHAR(32),
    @middle_name      NVARCHAR(64) = NULL,
    @phone            NVARCHAR(32) = NULL,
    @citizenship      NVARCHAR(64) = N'Беларусь',
    @birth_date       DATE         = NULL,
    @new_id           INT          OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO dbo.Guests
        (last_name, first_name, middle_name,
         passport_number, phone, citizenship, birth_date)
    VALUES
        (@last_name, @first_name, @middle_name,
         @passport_number, @phone, @citizenship, @birth_date);

    SET @new_id = SCOPE_IDENTITY();
END;
GO

-- Заселение гостя
CREATE PROCEDURE dbo.sp_CheckInGuest
    @guest_id    INT,
    @room_id     INT,
    @employee_id INT,
    @new_stay_id INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    IF dbo.fn_RoomIsAvailable(@room_id) = 0
    BEGIN
        THROW 50001, N'Выбранный номер недоступен для заселения.', 1;
    END

    INSERT INTO dbo.Stays (guest_id, room_id, employee_id)
    VALUES (@guest_id, @room_id, @employee_id);

    SET @new_stay_id = SCOPE_IDENTITY();
END;
GO

-- Выселение гостя c расчётом стоимости
CREATE PROCEDURE dbo.sp_CheckOutGuest
    @stay_id    INT,
    @total_cost DECIMAL(10, 2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET @total_cost = dbo.fn_CalculateStayCost(@stay_id);

    UPDATE dbo.Stays
       SET check_out_date = SYSDATETIME(),
           is_checked_out = 1,
           total_cost     = @total_cost
     WHERE stay_id = @stay_id AND is_checked_out = 0;

    IF @@ROWCOUNT = 0
        THROW 50002, N'Заселение не найдено или уже завершено.', 1;
END;
GO

-- Все свободные номера
CREATE PROCEDURE dbo.sp_GetAvailableRooms
AS
BEGIN
    SET NOCOUNT ON;
    SELECT * FROM dbo.vw_AvailableRooms ORDER BY room_number;
END;
GO

-- Отчёт за период
CREATE PROCEDURE dbo.sp_GetReportByPeriod
    @date_from DATE,
    @date_to   DATE
AS
BEGIN
    SET NOCOUNT ON;
    SELECT *
      FROM dbo.vw_StayDetails
     WHERE CAST(check_in_date AS DATE) BETWEEN @date_from AND @date_to
     ORDER BY check_in_date;
END;
GO
