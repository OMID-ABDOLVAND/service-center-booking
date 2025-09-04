from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey, Text, DateTime, Float, event
from app.database.db import SessionLocal
from sqlalchemy.orm import relationship, session, Session
from app.database.db import Base
from datetime import datetime
from sqlalchemy import Enum
import enum


class BookingType(enum.Enum):
    online = "online"
    in_person = "in_person"

class ServiceCenter(Base):
    __tablename__ = "service_centers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)

    technicians = relationship("Technician", back_populates="center")
    bookings = relationship("Booking", back_populates="center")

class Technician(Base):
    __tablename__ = "technicians"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    center_id = Column(Integer, ForeignKey("service_centers.id"))

    center = relationship("ServiceCenter", back_populates="technicians")
    bookings = relationship("Booking", back_populates="technician")

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    duration_minutes = Column(Integer)

    bookings = relationship("Booking", back_populates="service")

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    center_id = Column(Integer, ForeignKey("service_centers.id"))
    technician_id = Column(Integer, ForeignKey("technicians.id"))
    service_id = Column(Integer, ForeignKey("services.id"))
    customer_name = Column(String)
    booking_type = Column(Enum(BookingType), default=BookingType.in_person)
    start_time = Column(DateTime)
    end_time = Column(DateTime)

    center = relationship("ServiceCenter", back_populates="bookings")
    technician = relationship("Technician", back_populates="bookings")
    service = relationship("Service", back_populates="bookings")