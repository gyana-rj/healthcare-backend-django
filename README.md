# Healthcare Backend (Django + DRF + PostgreSQL + JWT)

A REST API where users can register, log in, manage patient and doctor records, and assign doctors to patients.

## Tech stack
- Django 6.1 and Django REST Framework 3.18
- PostgreSQL, through `psycopg` 3
- JWT authentication with `djangorestframework-simplejwt`
- Configuration from environment variables, loaded from `.env` with `python-dotenv`

## Project structure
```
healthcare/          # project config: settings, root urls, global exception handler
apps/
  accounts/          # custom User model (email login), register and login
  patients/          # Patient model and CRUD (scoped to the user who created it)
  doctors/           # Doctor model and CRUD (shared directory, only the creator can edit)
  mappings/          # Patient <-> Doctor assignments
  common/            # shared permissions
tests/test_api.py    # end-to-end API tests
postman_collection.json
```

## Setup
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env            # then fill in DJANGO_SECRET_KEY and your Postgres credentials
createdb healthcare             # or: CREATE DATABASE healthcare; in psql

python manage.py migrate
python manage.py runserver
```
Run the tests (they need a Postgres user that can create a test database):
```bash
python manage.py test tests
```

## API
Every endpoint except register and login needs the header `Authorization: Bearer <access_token>`.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register with `name`, `email`, `password` |
| POST | `/api/auth/login/` | Log in with `email`, `password`. Returns `access` and `refresh` tokens |
| POST | `/api/auth/token/refresh/` | Get a new access token from `refresh` (extra) |
| POST | `/api/patients/` | Create a patient |
| GET | `/api/patients/` | List the patients the current user created |
| GET/PUT/DELETE | `/api/patients/<id>/` | Get, update or delete one patient (owner only) |
| POST | `/api/doctors/` | Create a doctor |
| GET | `/api/doctors/` | List all doctors |
| GET/PUT/DELETE | `/api/doctors/<id>/` | Get a doctor. Update and delete are limited to its creator |
| POST | `/api/mappings/` | Assign a doctor to a patient: `{"patient": 1, "doctor": 2}` |
| GET | `/api/mappings/` | List all mappings for the current user's patients |
| GET | `/api/mappings/<patient_id>/` | List all doctors assigned to that patient |
| DELETE | `/api/mappings/<id>/` | Remove a mapping, by mapping id |

### Example payloads
```json
// POST /api/patients/
{"name": "John Doe", "date_of_birth": "1990-05-01", "gender": "male",
 "email": "john@example.com", "phone": "+91 9876543210", "address": "…", "medical_history": "…"}

// POST /api/doctors/
{"name": "Smith", "specialization": "Cardiology", "email": "smith@hosp.com",
 "phone": "+91 9123456780", "years_of_experience": 10}
```

### Design notes
- **Ownership:** patients are private to the user who created them. Doctors work as a shared directory: any authenticated user can read them, but only the creator can edit or delete one. Users can only create mappings for their own patients.
- **Mapping URL:** the spec uses `/api/mappings/<x>/` for two things. `GET` reads `<x>` as a **patient id**, and `DELETE` reads it as a **mapping id**, as the spec says.
- **Validation:** emails must be unique (case-insensitive), Django's password strength rules apply, date of birth can't be in the future, phone numbers must match a basic format, and the same doctor can't be assigned to the same patient twice (there is a DB constraint too).
- **Errors:** all errors come back in one shape: `{"success": false, "error": {...}}`.
