from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.database import models
from datetime import datetime, timedelta, time
from typing import List, Optional

class BookingService:
    def __init__(self, db: Session):
        self.db = db
        
    def get_available_slots(self, date: datetime.date, service_id: int) -> List[str]:
        """پیدا کردن زمان‌های موجود برای رزرو"""
        
        service = self.db.query(models.Service).filter(models.Service.id == service_id).first()
        if not service:
            raise HTTPException(status_code=404, detail="سرویس درخواستی معتبر نیست")
            
        work_start = time(9, 0)
        work_end = time(17, 0)
        
        technicians = self.db.query(models.Technician).all()
        available_slots = set()
        
        for technician in technicians:
            bookings = self.db.query(models.Booking).filter(
                and_(
                    models.Booking.technician_id == technician.id,
                    models.Booking.start_time >= datetime.combine(date, time.min),
                    models.Booking.start_time < datetime.combine(date + timedelta(days=1), time.min)
                )
            ).order_by(models.Booking.start_time).all()
            
            free_slots = self._calculate_free_slots(
                date, work_start, work_end, bookings, service.duration_minutes
            )
            available_slots.update(free_slots)
            
        return sorted(list(available_slots))
    
    def _calculate_free_slots(self, date: datetime.date, work_start: time, 
                            work_end: time, bookings: List[models.Booking], 
                            service_duration: int) -> List[str]:
        """محاسبه بازه‌های آزاد کارشناس"""
        
        slots = []
        current_time = datetime.combine(date, work_start)
        work_end_datetime = datetime.combine(date, work_end)
        
        for booking in bookings:
            while current_time + timedelta(minutes=service_duration) <= booking.start_time:
                if current_time + timedelta(minutes=service_duration) <= work_end_datetime:
                    slots.append(current_time.strftime("%H:%M"))
                current_time += timedelta(minutes=30)
                
            current_time = max(current_time, booking.end_time)
            
        while current_time + timedelta(minutes=service_duration) <= work_end_datetime:
            slots.append(current_time.strftime("%H:%M"))
            current_time += timedelta(minutes=30)
            
        return slots
    
    def create_booking(self, service_id: int, customer_name: str, 
                      booking_type: str, start_time: datetime) -> dict:
        """ایجاد رزرو جدید"""
        
        if booking_type not in ["online", "in_person"]:
            raise HTTPException(status_code=400, detail="نوع رزرو باید 'online' یا 'in_person' باشد")
            
        try:
            service = self.db.query(models.Service).filter(models.Service.id == service_id).first()
            if not service:
                raise HTTPException(status_code=404, detail="سرویس درخواستی معتبر نیست")
                
            end_time = start_time + timedelta(minutes=service.duration_minutes)
            
            available_technician = self._find_available_technician(start_time, end_time)
            
            if not available_technician:
                raise HTTPException(status_code=409, detail="هیچ کارشناس آزادی در این زمان وجود ندارد")
                
            new_booking = models.Booking(
                center_id=1,
                technician_id=available_technician.id,
                service_id=service_id,
                customer_name=customer_name,
                booking_type=booking_type,
                start_time=start_time,
                end_time=end_time
            )
            
            self.db.add(new_booking)
            self.db.commit()
            self.db.refresh(new_booking)
            
            return {
                "booking_id": new_booking.id,
                "assigned_technician": {
                    "id": available_technician.id,
                    "name": available_technician.name
                },
                "service_name": service.name,
                "customer_name": customer_name,
                "start_time": start_time,
                "end_time": end_time
            }
            
        except Exception as e:
            self.db.rollback()
            raise e
            
    def _find_available_technician(self, start_time: datetime, 
                                 end_time: datetime) -> Optional[models.Technician]:
        """پیدا کردن کارشناس آزاد با قفل کردن رکورد"""
        
        conflicting_bookings = self.db.query(models.Booking.technician_id).filter(
            or_(
                and_(models.Booking.start_time <= start_time, models.Booking.end_time > start_time),
                and_(models.Booking.start_time < end_time, models.Booking.end_time >= end_time),
                and_(models.Booking.start_time >= start_time, models.Booking.end_time <= end_time)
            )
        ).subquery()
        
        available_technician = self.db.query(models.Technician).filter(
            ~models.Technician.id.in_(conflicting_bookings)
        ).with_for_update().first()
        
        return available_technician
