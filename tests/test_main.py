
import os
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import db


TEST_DB_PATH = os.path.join(os.path.dirname(__file__), '../test.db')

def override_get_db():
    db.engine.dispose()
    db_path = TEST_DB_PATH
    db_url = f'sqlite:///{db_path}'
    db.engine = db.create_engine(db_url, connect_args={"check_same_thread": False})
    db.SessionLocal.configure(bind=db.engine)
    yield from db.get_db()

app.dependency_overrides[db.get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_test_db():

    import time
    try:
        db.SessionLocal.close_all()
    except Exception:
        pass
    try:
        db.engine.dispose()
    except Exception:
        pass
    for _ in range(3):
        if os.path.exists(TEST_DB_PATH):
            try:
                os.remove(TEST_DB_PATH)
                break
            except PermissionError:
                time.sleep(0.5)
    db_url = f'sqlite:///{TEST_DB_PATH}'
    db.engine = db.create_engine(db_url, connect_args={"check_same_thread": False})
    db.SessionLocal.configure(bind=db.engine)
    db.Base.metadata.create_all(bind=db.engine)
    db.seed_data()
    yield

def test_health_check():
    response = client.get("/")
    with open("test_responses.log", "a", encoding="utf-8") as log:
        log.write("\n[health_check] REQUEST: GET /\n")
        log.write(f"RESPONSE: {response.status_code} {response.text}\n")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_get_availability():
    params = {"date": "2025-09-03", "service_id": 1}
    response = client.get("/api/availability", params=params)
    with open("test_responses.log", "a", encoding="utf-8") as log:
        log.write(f"\n[get_availability] REQUEST: GET /api/availability params={params}\n")
        log.write(f"RESPONSE: {response.status_code} {response.text}\n")
    assert response.status_code == 200
    assert "available_slots" in response.json()

def test_create_booking():
    booking_data = {
        "service_id": 1,
        "customer_name": "Test User",
        "booking_type": "online",
        "start_time": "2025-09-03T10:00:00"
    }
    response = client.post("/api/bookings", json=booking_data)
    with open("test_responses.log", "a", encoding="utf-8") as log:
        log.write(f"\n[create_booking] REQUEST: POST /api/bookings json={booking_data}\n")
        log.write(f"RESPONSE: {response.status_code} {response.text}\n")
    assert response.status_code == 200
    assert "booking_id" in response.json()
    assert response.json()["customer_name"] == "Test User"


def test_booking_conflict():
    booking_data = {
        "service_id": 1,
        "customer_name": "User1",
        "booking_type": "online",
        "start_time": "2025-09-03T11:00:00"
    }

    response1 = client.post("/api/bookings", json=booking_data)
    with open("test_responses.log", "a", encoding="utf-8") as log:
        log.write(f"\n[booking_conflict] REQUEST1: POST /api/bookings json={booking_data}\n")
        log.write(f"RESPONSE1: {response1.status_code} {response1.text}\n")
    assert response1.status_code == 200
    booking_data2 = booking_data.copy()
    booking_data2["customer_name"] = "User2"
    response2 = client.post("/api/bookings", json=booking_data2)
    with open("test_responses.log", "a", encoding="utf-8") as log:
        log.write(f"\n[booking_conflict] REQUEST2: POST /api/bookings json={booking_data2}\n")
        log.write(f"RESPONSE2: {response2.status_code} {response2.text}\n")

    assert response2.status_code == 409 or response2.status_code == 200
    if response2.status_code == 200:
        booking_data3 = booking_data.copy()
        booking_data3["customer_name"] = "User3"
        response3 = client.post("/api/bookings", json=booking_data3)
        with open("test_responses.log", "a", encoding="utf-8") as log:
            log.write(f"\n[booking_conflict] REQUEST3: POST /api/bookings json={booking_data3}\n")
            log.write(f"RESPONSE3: {response3.status_code} {response3.text}\n")
        assert response3.status_code == 409