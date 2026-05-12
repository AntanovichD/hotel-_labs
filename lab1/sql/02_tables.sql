-- =============================================================
-- 02_tables.sql — 7 таблиц предметной области «Гостиница»
-- =============================================================
USE HotelDB;
GO

-- 1. Справочник типов номеров
CREATE TABLE dbo.RoomTypes
(
    type_id      INT            IDENTITY(1, 1) NOT NULL,
    type_name    NVARCHAR(64)   NOT NULL,
    description  NVARCHAR(256)  NULL,
    base_price   DECIMAL(10, 2) NOT NULL,
    CONSTRAINT PK_RoomTypes              PRIMARY KEY (type_id),
    CONSTRAINT UQ_RoomTypes_Name         UNIQUE (type_name),
    CONSTRAINT CK_RoomTypes_PriceNonNeg  CHECK (base_price >= 0)
);
GO

-- 2. Номера
CREATE TABLE dbo.Rooms
(
    room_id      INT          IDENTITY(1, 1) NOT NULL,
    room_number  NVARCHAR(16) NOT NULL,
    type_id      INT          NOT NULL,
    floor        INT          NOT NULL,
    capacity     INT          NOT NULL,
    status       NVARCHAR(16) NOT NULL CONSTRAINT DF_Rooms_Status DEFAULT (N'Свободен'),
    CONSTRAINT PK_Rooms PRIMARY KEY (room_id),
    CONSTRAINT UQ_Rooms_Number UNIQUE (room_number),
    CONSTRAINT FK_Rooms_Types  FOREIGN KEY (type_id) REFERENCES dbo.RoomTypes(type_id),
    CONSTRAINT CK_Rooms_Floor    CHECK (floor BETWEEN 1 AND 30),
    CONSTRAINT CK_Rooms_Capacity CHECK (capacity BETWEEN 1 AND 6),
    CONSTRAINT CK_Rooms_Status   CHECK (status IN (N'Свободен', N'Занят', N'Ремонт'))
);
GO

-- 3. Гости
CREATE TABLE dbo.Guests
(
    guest_id        INT          IDENTITY(1, 1) NOT NULL,
    last_name       NVARCHAR(64) NOT NULL,
    first_name      NVARCHAR(64) NOT NULL,
    middle_name     NVARCHAR(64) NULL,
    passport_number NVARCHAR(32) NOT NULL,
    phone           NVARCHAR(32) NULL,
    citizenship     NVARCHAR(64) NOT NULL CONSTRAINT DF_Guests_Citizenship DEFAULT (N'Беларусь'),
    birth_date      DATE         NULL,
    CONSTRAINT PK_Guests PRIMARY KEY (guest_id),
    CONSTRAINT UQ_Guests_Passport UNIQUE (passport_number)
);
GO

-- 4. Сотрудники
CREATE TABLE dbo.Employees
(
    employee_id  INT          IDENTITY(1, 1) NOT NULL,
    last_name    NVARCHAR(64) NOT NULL,
    first_name   NVARCHAR(64) NOT NULL,
    position     NVARCHAR(64) NOT NULL,
    phone        NVARCHAR(32) NULL,
    hire_date    DATE         NOT NULL CONSTRAINT DF_Employees_Hire DEFAULT (CAST(GETDATE() AS DATE)),
    CONSTRAINT PK_Employees PRIMARY KEY (employee_id)
);
GO

-- 5. Заселения
CREATE TABLE dbo.Stays
(
    stay_id         INT       IDENTITY(1, 1) NOT NULL,
    guest_id        INT       NOT NULL,
    room_id         INT       NOT NULL,
    employee_id     INT       NOT NULL,
    check_in_date   DATETIME2(0) NOT NULL CONSTRAINT DF_Stays_CheckIn DEFAULT (SYSDATETIME()),
    check_out_date  DATETIME2(0) NULL,
    is_checked_out  BIT       NOT NULL CONSTRAINT DF_Stays_Out DEFAULT (0),
    total_cost      DECIMAL(10, 2) NULL,
    CONSTRAINT PK_Stays PRIMARY KEY (stay_id),
    CONSTRAINT FK_Stays_Guests    FOREIGN KEY (guest_id)    REFERENCES dbo.Guests(guest_id),
    CONSTRAINT FK_Stays_Rooms     FOREIGN KEY (room_id)     REFERENCES dbo.Rooms(room_id),
    CONSTRAINT FK_Stays_Employees FOREIGN KEY (employee_id) REFERENCES dbo.Employees(employee_id),
    CONSTRAINT CK_Stays_Dates CHECK (check_out_date IS NULL OR check_out_date >= check_in_date)
);
GO

-- 6. Услуги
CREATE TABLE dbo.Services
(
    service_id   INT            IDENTITY(1, 1) NOT NULL,
    service_name NVARCHAR(64)   NOT NULL,
    price        DECIMAL(10, 2) NOT NULL,
    CONSTRAINT PK_Services PRIMARY KEY (service_id),
    CONSTRAINT UQ_Services_Name UNIQUE (service_name),
    CONSTRAINT CK_Services_PriceNonNeg CHECK (price >= 0)
);
GO

-- 7. Оказанные услуги
CREATE TABLE dbo.StayServices
(
    stay_service_id INT           IDENTITY(1, 1) NOT NULL,
    stay_id         INT           NOT NULL,
    service_id      INT           NOT NULL,
    service_date    DATETIME2(0)  NOT NULL CONSTRAINT DF_StaySvc_Date DEFAULT (SYSDATETIME()),
    quantity        INT           NOT NULL CONSTRAINT DF_StaySvc_Qty DEFAULT (1),
    CONSTRAINT PK_StayServices PRIMARY KEY (stay_service_id),
    CONSTRAINT FK_StaySvc_Stay    FOREIGN KEY (stay_id)    REFERENCES dbo.Stays(stay_id)       ON DELETE CASCADE,
    CONSTRAINT FK_StaySvc_Service FOREIGN KEY (service_id) REFERENCES dbo.Services(service_id),
    CONSTRAINT CK_StaySvc_Qty_Positive CHECK (quantity > 0)
);
GO
