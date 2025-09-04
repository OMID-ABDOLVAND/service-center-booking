from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from app.database import db
from app.database.models import Base
from app.api import booking

app = FastAPI(
    title="Service Center Reservation",
    description="Reservation Sysytem Dashboard",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(booking.router, prefix="/api", tags=["booking"])

@app.on_event("startup")
async def startup_event():
    Base.metadata.create_all(bind=db.engine)
    db.seed_data()


@app.get("/", tags=["Health Check"])
def health_check():
    return {"status": "ok", "message": "Service Center Reservation API is running."}