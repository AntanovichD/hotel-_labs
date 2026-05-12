-- =============================================================
-- 06_triggers.sql — 4 триггера
-- =============================================================
USE HotelDB;
GO

IF OBJECT_ID('dbo.tr_Stays_AfterInsert',         'TR') IS NOT NULL DROP TRIGGER dbo.tr_Stays_AfterInsert;
IF OBJECT_ID('dbo.tr_Stays_AfterCheckOut',       'TR') IS NOT NULL DROP TRIGGER dbo.tr_Stays_AfterCheckOut;
IF OBJECT_ID('dbo.tr_Stays_PreventDoubleBooking','TR') IS NOT NULL DROP TRIGGER dbo.tr_Stays_PreventDoubleBooking;
IF OBJECT_ID('dbo.tr_Stays_AfterDelete',         'TR') IS NOT NULL DROP TRIGGER dbo.tr_Stays_AfterDelete;
GO

-- При заселении автоматически выставить статус «Занят»
CREATE TRIGGER dbo.tr_Stays_AfterInsert
ON dbo.Stays
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE r
       SET status = N'Занят'
      FROM dbo.Rooms r
      JOIN inserted i ON i.room_id = r.room_id
     WHERE i.is_checked_out = 0;
END;
GO

-- При выселении вернуть статус «Свободен»
CREATE TRIGGER dbo.tr_Stays_AfterCheckOut
ON dbo.Stays
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF UPDATE(is_checked_out)
    BEGIN
        UPDATE r
           SET status = N'Свободен'
          FROM dbo.Rooms r
          JOIN inserted i ON i.room_id = r.room_id
          JOIN deleted  d ON d.stay_id = i.stay_id
         WHERE d.is_checked_out = 0 AND i.is_checked_out = 1;
    END
END;
GO

-- Запрет двойного заселения в один и тот же номер
CREATE TRIGGER dbo.tr_Stays_PreventDoubleBooking
ON dbo.Stays
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (
        SELECT 1
          FROM inserted i
          JOIN dbo.Stays s ON s.room_id = i.room_id
         WHERE s.is_checked_out = 0 AND i.is_checked_out = 0)
    BEGIN
        THROW 50003, N'В этот номер уже заселён другой гость.', 1;
    END

    INSERT INTO dbo.Stays
        (guest_id, room_id, employee_id, check_in_date,
         check_out_date, is_checked_out, total_cost)
    SELECT guest_id, room_id, employee_id, check_in_date,
           check_out_date, is_checked_out, total_cost
    FROM inserted;
END;
GO

-- При удалении незавершённого заселения вернуть номер в «Свободен»
CREATE TRIGGER dbo.tr_Stays_AfterDelete
ON dbo.Stays
AFTER DELETE
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE r
       SET status = N'Свободен'
      FROM dbo.Rooms r
      JOIN deleted d ON d.room_id = r.room_id
     WHERE d.is_checked_out = 0;
END;
GO
