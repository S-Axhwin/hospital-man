# Hospital Management System — Backend API

## Quick Start

```bash
# 1. Clone and setup
git clone <your-repo>
cd hospital_management

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your DB/Redis credentials

# 5. Run migrations
python manage.py makemigrations
python manage.py migrate

# 6. Create superuser (Admin)
python manage.py createsuperuser

# 7. Run server
python manage.py runserver
```

**Or with Docker:**
```bash
docker-compose up --build
```

---

## API Base URL
```
http://localhost:8000/api/
```

## Interactive Docs
- Swagger UI: `http://localhost:8000/api/docs/`
- ReDoc:       `http://localhost:8000/api/redoc/`

---

## Authentication

All protected endpoints require:
```
Authorization: Bearer <access_token>
```

### Auth Endpoints

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/api/auth/login/` | Public | Login → returns access + refresh tokens |
| POST | `/api/auth/logout/` | Auth | Blacklist refresh token |
| POST | `/api/auth/register/` | Admin | Create a new user |
| POST | `/api/auth/token/refresh/` | Public | Get new access token |
| GET/PUT | `/api/auth/me/` | Auth | View/update own profile |
| PUT | `/api/auth/change-password/` | Auth | Change password |
| GET | `/api/auth/users/` | Admin | List all users |
| GET/PUT/DELETE | `/api/auth/users/<id>/` | Admin | Manage specific user |

**Login Request:**
```json
POST /api/auth/login/
{
  "email": "admin@hospital.com",
  "password": "yourpassword"
}
```

**Login Response:**
```json
{
  "access": "<jwt_access_token>",
  "refresh": "<jwt_refresh_token>",
  "user": {
    "id": 1,
    "email": "admin@hospital.com",
    "full_name": "John Smith",
    "role": "admin",
    "is_active": true
  }
}
```

---

## Roles & Access Control

| Role | Access Level |
|------|-------------|
| **Admin** | Full access to everything |
| **Doctor** | Own profile, assigned appointments, prescriptions, dashboard |
| **Patient** | Own profile, book/cancel appointments, view prescriptions & invoices |

---

## Doctor Endpoints

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/doctors/` | All auth | List all doctors |
| POST | `/api/doctors/create/` | Admin | Create doctor profile |
| GET/PUT | `/api/doctors/me/` | Doctor | Own profile |
| GET | `/api/doctors/<id>/` | All auth | Doctor detail |
| PUT/DELETE | `/api/doctors/<id>/` | Admin | Update/delete doctor |
| GET/POST | `/api/doctors/<id>/schedule/` | Auth / Admin+Doctor | View/set schedule |
| GET/PUT/DELETE | `/api/doctors/schedule/<id>/` | Admin+Doctor | Manage schedule slot |
| GET | `/api/doctors/specializations/` | All auth | List specializations |
| POST | `/api/doctors/specializations/` | Admin | Add specialization |

**Query Filters:**
```
GET /api/doctors/?specialization=2&is_available=true
```

---

## Patient Endpoints

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/patients/` | Admin + Doctor | List all patients |
| POST | `/api/patients/create/` | Admin | Create patient profile |
| GET/PUT | `/api/patients/me/` | Patient | Own profile |
| GET | `/api/patients/<id>/` | Admin + Doctor | Patient detail |
| PUT/DELETE | `/api/patients/<id>/` | Admin | Update/delete patient |

```
GET /api/patients/?search=john
```

---

## Appointment Endpoints

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/appointments/` | All auth | Role-filtered list |
| POST | `/api/appointments/create/` | Admin | Create appointment |
| POST | `/api/appointments/book/` | Patient | Patient books appointment |
| GET | `/api/appointments/<id>/` | All auth | Appointment detail |
| PATCH | `/api/appointments/<id>/status/` | Admin + Doctor | Update status/notes |
| PATCH | `/api/appointments/<id>/cancel/` | Patient | Cancel own appointment |
| GET | `/api/appointments/doctor/<id>/by-date/?date=2025-01-15` | All auth | Doctor's slots on a date |

**Book Appointment (Patient):**
```json
POST /api/appointments/book/
{
  "doctor": 1,
  "date": "2025-02-10",
  "start_time": "10:00",
  "end_time": "10:30",
  "reason": "Fever and headache"
}
```

**Status values:** `pending`, `confirmed`, `completed`, `cancelled`, `no_show`

**Query Filters:**
```
GET /api/appointments/?status=pending&date=2025-01-15
```

---

## Prescription Endpoints

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/prescriptions/` | All auth | Role-filtered list |
| POST | `/api/prescriptions/create/` | Doctor | Write a prescription |
| GET/PUT | `/api/prescriptions/<id>/` | All auth | View/update prescription |

**Create Prescription (Doctor):**
```json
POST /api/prescriptions/create/
{
  "appointment": 5,
  "diagnosis": "Viral fever with mild dehydration",
  "notes": "Rest for 3 days, drink plenty of fluids",
  "follow_up": "2025-02-15",
  "medications": [
    {
      "name": "Paracetamol",
      "dosage": "500mg",
      "frequency": "thrice_daily",
      "duration": "5 days",
      "instructions": "Take after meals"
    },
    {
      "name": "ORS Sachets",
      "dosage": "1 sachet",
      "frequency": "twice_daily",
      "duration": "3 days",
      "instructions": "Mix in 200ml water"
    }
  ]
}
```

---

## Billing Endpoints

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/billing/invoices/` | Admin + Patient | Role-filtered invoices |
| POST | `/api/billing/invoices/create/` | Admin | Create invoice |
| GET/PUT | `/api/billing/invoices/<id>/` | All auth | View/edit invoice |
| PATCH | `/api/billing/invoices/<id>/pay/` | Admin | Record payment |

**Create Invoice:**
```json
POST /api/billing/invoices/create/
{
  "appointment": 5,
  "consultation_fee": 500.00,
  "additional_charges": 150.00,
  "discount": 50.00,
  "tax": 5,
  "notes": "Lab test charges included"
}
```

**Record Payment:**
```json
PATCH /api/billing/invoices/3/pay/
{
  "amount_paid": 630.00,
  "payment_method": "card",
  "paid_at": "2025-01-15T14:30:00Z"
}
```

---

## Dashboard Endpoints

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/dashboard/admin/` | Admin | System-wide stats (cached 5min) |
| GET | `/api/dashboard/doctor/` | Doctor | Own stats (cached 2min) |
| GET | `/api/dashboard/patient/` | Patient | Own summary (cached 1min) |

**Admin Dashboard Response:**
```json
{
  "overview": {
    "total_doctors": 12,
    "total_patients": 340,
    "total_appointments": 1200,
    "today_appointments": 28
  },
  "appointments_by_status": {
    "pending": 45,
    "confirmed": 12,
    "completed": 1100,
    "cancelled": 43
  },
  "revenue": {
    "total": 450000.00,
    "this_month": 38000.00,
    "pending": 12500.00
  },
  "top_doctors": [...],
  "recent_appointments": [...]
}
```

---

## Project Structure

```
hospital_management/
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── gunicorn.conf.py
│
├── hospital_management/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── apps/
    ├── accounts/          # Custom User + JWT Auth
    │   ├── models.py      # User model with roles
    │   ├── serializers.py
    │   ├── views.py
    │   ├── urls.py
    │   ├── permissions.py # IsAdmin, IsDoctor, IsPatient, etc.
    │   └── admin.py
    │
    ├── doctors/           # Doctor profiles + schedules
    ├── patients/          # Patient profiles
    ├── appointments/      # Booking + status management
    ├── prescriptions/     # Diagnosis + medications
    ├── billing/           # Invoices + payments
    └── dashboard/         # Redis-cached analytics
```

---

## Role-based Permission Matrix

| Action | Admin | Doctor | Patient |
|--------|-------|--------|---------|
| Create users | ✅ | ❌ | ❌ |
| View all doctors | ✅ | ✅ | ✅ |
| Manage specializations | ✅ | ❌ | ❌ |
| View all patients | ✅ | ✅ | ❌ |
| Book appointments | ✅ | ❌ | ✅ |
| Update appointment status | ✅ | ✅ | ❌ |
| Cancel own appointment | ❌ | ❌ | ✅ |
| Write prescriptions | ❌ | ✅ | ❌ |
| View own prescriptions | ❌ | ✅ | ✅ |
| Create invoices | ✅ | ❌ | ❌ |
| Record payments | ✅ | ❌ | ❌ |
| View own invoices | ❌ | ❌ | ✅ |
| Admin dashboard | ✅ | ❌ | ❌ |
| Doctor dashboard | ❌ | ✅ | ❌ |
| Patient dashboard | ❌ | ❌ | ✅ |
