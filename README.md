
# 🚗 سیستم رزرواسیون تعمیرگاه مرکزی (Service Center Booking API)

یک سیستم مدرن و مقیاس‌پذیر برای مدیریت رزرو سرویس‌های تعمیرگاه با تخصیص اتوماتیک کارشناس و جلوگیری از رزرو همزمان.

---

## ✨ ویژگی‌های کلیدی

- **رزرو بدون تداخل:** جلوگیری از رزرو مضاعف با تراکنش اتمی و قفل رکورد
- **تخصیص هوشمند کارشناس:** انتخاب خودکار تکنسین آزاد بر اساس ظرفیت
- **پشتیبانی از رزرو آنلاین و حضوری**
- **مستندسازی خودکار و کامل API**
- **تست خودکار و لاگ کامل درخواست/پاسخ**
- **قابل توسعه و مناسب برای Production**

---

## 🚀 نصب و راه‌اندازی سریع

### تنظیم متغیرهای محیطی (env)
یک فایل `.env` در ریشه پروژه ایجاد کنید و مقدار زیر را قرار دهید:

```env
SQLLITE_URL=sqlite:///./reservation.db
```
 برای تست‌ها مقدار زیر پیشنهاد می‌شود در فایل `.env.sample`:
```env.test
SQLLITE_URL=sqlite:///./test.db
```
---

### پیش‌نیازها
- Python 3.8+
- pip

### مراحل نصب
```bash
git clone https://github.com/OMID-ABDOLVAND/service-center-booking.git
cd service-center-booking
python -m venv venv
venv\Scripts\activate  # یا source venv/bin/activate
pip install -r requirements.txt
```

### اجرای برنامه
```bash
uvicorn app.main:app --reload
```
سرویس روی `http://localhost:8000` اجرا می‌شود.


## 🧪 تست و توسعه

### اجرای تست‌ها
```bash
pytest -v tests/test_main.py
```
تمام سناریوهای مهم رزرو و تداخل به صورت خودکار تست می‌شوند و لاگ درخواست/پاسخ در `test_responses.log` ذخیره می‌شود.

### سناریوهای تست (pytest)
1. **health_check:** بررسی سلامت API
2. **get_availability:** دریافت بازه‌های آزاد
3. **create_booking:** ثبت رزرو جدید
4. **booking_conflict:** رزرو همزمان چند کاربر برای یک بازه و جلوگیری از overbooking (حتی با چند تکنسین)

---

## 🗂 ساختار پروژه

```
service-center-booking/
├── app/
│   ├── main.py              # نقطه شروع FastAPI
│   ├── api/booking.py       # اندپوینت‌های رزرو
│   ├── database/            # مدل‌ها و اسکیما و seed
│   ├── utils.py             # منطق تخصیص و مدیریت رزرو
│   └── ...
├── tests/test_main.py       # تست‌های اصلی و سناریوهای تداخل
├── requirements.txt         # وابستگی‌ها
├── README.md
└── ...
```



پس از اجرای برنامه، مستندات کامل API در آدرس‌های زیر قابل دسترسی است:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

### Endpoints اصلی

| Method | Endpoint | توضیحات |
| :-- | :-- | :-- |
| GET | `/api/availability` | دریافت زمان‌های موجود برای رزرو |
| POST | `/api/bookings` | ایجاد رزرو جدید |
| GET | `/` | اطلاعات کلی API |

## مثال‌های استفاده

### دریافت زمان‌های موجود

```bash
curl "http://localhost:8000/api/availability?date=2025-09-15&service_id=1"
```

**پاسخ:**

```json
{
  "available_slots": ["09:00", "09:30", "11:00", "14:30"]
}
```


### ایجاد رزرو جدید

```bash
curl -X POST "http://localhost:8000/api/bookings" \
     -H "Content-Type: application/json" \
     -d '{
       "service_id": 1,
       "customer_name": "علی احمدی",
       "booking_type": "online",
       "start_time": "2025-09-15T10:00:00"
     }'
```

**پاسخ:**

```json
{
  "booking_id": 124,
  "assigned_technician": {
    "id": 2,
    "name": "مهندس اکبری"
  },
  "service_name": "تعویض روغن",
  "customer_name": "علی احمدی",
  "start_time": "2025-09-15T10:00:00Z",
  "end_time": "2025-09-15T10:30:00Z"
}
```


### انتخاب تکنولوژی‌ها

- **FastAPI**: برای سرعت بالا، type hints و مستندسازی خودکار
- **SQLAlchemy**: برای ORM قدرتمند و پشتیبانی از تراکنش‌ها
- **SQLite**: برای سادگی در توسعه و تست
- **Pydantic**: برای validation قوی و type safety


### مدیریت تراکنش‌ها

- تراکنش‌های اتمی برای تضمین یکپارچگی داده‌ها 
- Rollback خودکار در صورت بروز خطا
- Row-level locking برای جلوگیری از race conditions