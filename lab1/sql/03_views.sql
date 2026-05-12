-- =============================================================
-- 03_views.sql — 4 представления
-- =============================================================
USE HotelDB;
GO

IF OBJECT_ID('dbo.vw_CurrentGuests',  'V') IS NOT NULL DROP VIEW dbo.vw_CurrentGuests;
IF OBJECT_ID('dbo.vw_AvailableRooms', 'V') IS NOT NULL DROP VIEW dbo.vw_AvailableRooms;
IF OBJECT_ID('dbo.vw_StayDetails',    'V') IS NOT NULL DROP VIEW dbo.vw_StayDetails;
IF OBJECT_ID('dbo.vw_RoomOccupancy',  'V') IS NOT NULL DROP VIEW dbo.vw_RoomOccupancy;
GO

CREATE VIEW dbo.vw_CurrentGuests AS
SELECT  s.stay_id,
        g.last_name + N' ' + g.first_name
            + ISNULL(N' ' + g.middle_name, N'') AS guest_name,
        g.passport_number,
        r.room_number,
        rt.type_name,
        s.check_in_date,
        DATEDIFF(DAY, s.check_in_date, SYSDATETIME()) AS days_in_hotel
FROM dbo.Stays s
JOIN dbo.Guests     g  ON g.guest_id = s.guest_id
JOIN dbo.Rooms      r  ON r.room_id  = s.room_id
JOIN dbo.RoomTypes  rt ON rt.type_id = r.type_id
WHERE s.is_checked_out = 0;
GO

CREATE VIEW dbo.vw_AvailableRooms AS
SELECT  r.room_id,
        r.room_number,
        rt.type_name,
        r.floor,
        r.capacity,
        rt.base_price
FROM dbo.Rooms     r
JOIN dbo.RoomTypes rt ON rt.type_id = r.type_id
WHERE r.status = N'Свободен';
GO

CREATE VIEW dbo.vw_StayDetails AS
SELECT  s.stay_id,
        g.last_name + N' ' + g.first_name AS guest_name,
        r.room_number,
        rt.type_name,
        s.check_in_date,
        s.check_out_date,
        s.is_checked_out,
        e.last_name + N' ' + e.first_name AS employee_name,
        s.total_cost
FROM dbo.Stays s
JOIN dbo.Guests     g  ON g.guest_id    = s.guest_id
JOIN dbo.Rooms      r  ON r.room_id     = s.room_id
JOIN dbo.RoomTypes  rt ON rt.type_id    = r.type_id
JOIN dbo.Employees  e  ON e.employee_id = s.employee_id;
GO

CREATE VIEW dbo.vw_RoomOccupancy AS
SELECT  rt.type_name,
        COUNT(r.room_id) AS total_rooms,
        SUM(CASE WHEN r.status = N'Занят'    THEN 1 ELSE 0 END) AS occupied,
        SUM(CASE WHEN r.status = N'Свободен' THEN 1 ELSE 0 END) AS available,
        SUM(CASE WHEN r.status = N'Ремонт'   THEN 1 ELSE 0 END) AS maintenance
FROM dbo.RoomTypes rt
LEFT JOIN dbo.Rooms r ON r.type_id = rt.type_id
GROUP BY rt.type_name;
GO
