from fastapi import Depends, HTTPException, Query, APIRouter
from sqlalchemy.orm import Session
from datetime import date

from app.database.db import get_db
from app.database.schemas import BookingCreate, BookingResponse, AvailabilityResponse
from app.utils import BookingService

router = APIRouter()

@router.get("/availability", response_model=AvailabilityResponse)
async def get_availability(
    date: date = Query(..., description="تاریخ مورد نظر با فرمت YYYY-MM-DD"),
    service_id: int = Query(..., description="شناسه سرویس"),
    db: Session = Depends(get_db)
):
    try:
        booking_service = BookingService(db)
        available_slots = booking_service.get_available_slots(date, service_id)
        return AvailabilityResponse(available_slots=available_slots)
    
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/bookings", response_model=BookingResponse)
async def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db)
):
    try:
        booking_service = BookingService(db)
        result = booking_service.create_booking(
            service_id=booking_data.service_id,
            customer_name=booking_data.customer_name,
            booking_type=booking_data.booking_type,
            start_time=booking_data.start_time
        )
        return BookingResponse(**result)
    
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))