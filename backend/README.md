# Backend API

Minimal setup for local development (SQLite).

## Quick start (Windows cmd)

```bat
cd /d "f:\Blood Bank\backend"
env\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## Auth endpoints

Base URL: `http://127.0.0.1:8000/api/`

- `POST auth/register/`
- `POST auth/login/`
- `POST auth/refresh/`

### Register payload

```json
{
  "email": "user@example.com",
  "password": "StrongPass123",
  "first_name": "First",
  "last_name": "Last",
  "phone_number": "+880123456789",
  "role": "donor"
}
```

### Login payload (email or phone)

```json
{
  "email_or_phone": "user@example.com",
  "password": "StrongPass123"
}
```
