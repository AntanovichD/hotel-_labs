"""Лаб. 10. SQLAlchemy ORM поверх MS SQL Server (аналог Entity Framework)."""
from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import (Boolean, Column, Date, DateTime, ForeignKey, Integer,
                        Numeric, String, create_engine)
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

from common.db import _load_env_file  # noqa: E402


_load_env_file()

_url = URL.create(
    "mssql+pyodbc",
    username=os.getenv("MSSQL_USER") or None,
    password=os.getenv("MSSQL_PASSWORD") or None,
    host=os.getenv("MSSQL_SERVER", "localhost"),
    database=os.getenv("MSSQL_DATABASE", "HotelDB"),
    query={
        "driver":                 os.getenv("MSSQL_DRIVER", "ODBC Driver 17 for SQL Server"),
        "TrustServerCertificate": os.getenv("MSSQL_TRUST_CERT", "yes"),
        "Encrypt":                os.getenv("MSSQL_ENCRYPT",    "yes"),
        **({"Trusted_Connection": "yes"} if not os.getenv("MSSQL_USER") else {}),
    },
)
engine = create_engine(_url, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, future=True)

Base = declarative_base()


class RoomType(Base):
    __tablename__ = "RoomTypes"
    type_id     = Column(Integer,        primary_key=True, autoincrement=True)
    type_name   = Column(String(64),     unique=True, nullable=False)
    description = Column(String(256))
    base_price  = Column(Numeric(10, 2), nullable=False)
    rooms       = relationship("Room", back_populates="type")


class Room(Base):
    __tablename__ = "Rooms"
    room_id     = Column(Integer,    primary_key=True, autoincrement=True)
    room_number = Column(String(16), unique=True, nullable=False)
    type_id     = Column(Integer,    ForeignKey("RoomTypes.type_id"), nullable=False)
    floor       = Column(Integer,    nullable=False)
    capacity    = Column(Integer,    nullable=False)
    status      = Column(String(16), default="Свободен", nullable=False)
    type        = relationship("RoomType", back_populates="rooms")
    stays       = relationship("Stay", back_populates="room")


class Guest(Base):
    __tablename__ = "Guests"
    guest_id        = Column(Integer,    primary_key=True, autoincrement=True)
    last_name       = Column(String(64), nullable=False)
    first_name      = Column(String(64), nullable=False)
    middle_name     = Column(String(64))
    passport_number = Column(String(32), unique=True, nullable=False)
    phone           = Column(String(32))
    citizenship     = Column(String(64), default="Беларусь", nullable=False)
    birth_date      = Column(Date)
    stays           = relationship("Stay", back_populates="guest")


class Employee(Base):
    __tablename__ = "Employees"
    employee_id = Column(Integer,    primary_key=True, autoincrement=True)
    last_name   = Column(String(64), nullable=False)
    first_name  = Column(String(64), nullable=False)
    position    = Column(String(64), nullable=False)
    phone       = Column(String(32))
    hire_date   = Column(Date,       default=datetime.utcnow, nullable=False)
    stays       = relationship("Stay", back_populates="employee")


class Stay(Base):
    __tablename__ = "Stays"
    stay_id        = Column(Integer,        primary_key=True, autoincrement=True)
    guest_id       = Column(Integer,        ForeignKey("Guests.guest_id"),       nullable=False)
    room_id        = Column(Integer,        ForeignKey("Rooms.room_id"),         nullable=False)
    employee_id    = Column(Integer,        ForeignKey("Employees.employee_id"), nullable=False)
    check_in_date  = Column(DateTime,       nullable=False, default=datetime.utcnow)
    check_out_date = Column(DateTime)
    is_checked_out = Column(Boolean,        default=False, nullable=False)
    total_cost     = Column(Numeric(10, 2))

    guest    = relationship("Guest",    back_populates="stays")
    room     = relationship("Room",     back_populates="stays")
    employee = relationship("Employee", back_populates="stays")
    services = relationship("StayService", back_populates="stay",
                            cascade="all, delete-orphan")


class Service(Base):
    __tablename__ = "Services"
    service_id   = Column(Integer,        primary_key=True, autoincrement=True)
    service_name = Column(String(64),     unique=True, nullable=False)
    price        = Column(Numeric(10, 2), nullable=False)
    used         = relationship("StayService", back_populates="service")


class StayService(Base):
    __tablename__ = "StayServices"
    stay_service_id = Column(Integer,  primary_key=True, autoincrement=True)
    stay_id         = Column(Integer,  ForeignKey("Stays.stay_id"),       nullable=False)
    service_id      = Column(Integer,  ForeignKey("Services.service_id"), nullable=False)
    service_date    = Column(DateTime, default=datetime.utcnow, nullable=False)
    quantity        = Column(Integer,  default=1, nullable=False)
    stay    = relationship("Stay",    back_populates="services")
    service = relationship("Service", back_populates="used")
