from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.core.config import settings


SQLLITE_URL = settings.sqllite_url

engine = create_engine(SQLLITE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def seed_data():
    db = SessionLocal()
    try:
        from app.database.models import ServiceCenter, Technician, Service
        
        if db.query(ServiceCenter).count() > 0:
            return
            
        center = ServiceCenter(id=1, name="تعمیرگاه مرکزی")
        db.add(center)
        
        tech1 = Technician(id=1, name="مهندس اکبری", center_id=1)
        tech2 = Technician(id=2, name="مهندس محمدی", center_id=1)
        db.add_all([tech1, tech2])
        
        service1 = Service(id=1, name="تعویض روغن", duration_minutes=30)
        service2 = Service(id=2, name="عیب‌ یابی موتور", duration_minutes=120)
        service3 = Service(id=3, name="تعمیر ترمز", duration_minutes=60)
        db.add_all([service1, service2, service3])
        
        db.commit()
    finally:
        db.close()