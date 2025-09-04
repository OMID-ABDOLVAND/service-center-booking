from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional, Literal

class BookingCreate(BaseModel):
    service_id: int
    customer_name: str
    booking_type: Literal["online", "in_person"]
    start_time: datetime

class TechnicianInfo(BaseModel):
    id: int
    name: str

class BookingResponse(BaseModel):
    booking_id: int
    assigned_technician: TechnicianInfo
    service_name: str
    customer_name: str
    start_time: datetime
    end_time: datetime

class AvailabilityResponse(BaseModel):
    available_slots: List[str]

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
