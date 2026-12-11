# Valuable Properties — Madurai Real Estate Website

A polished Django 5.2 website for **Valuable Properties** (Madurai, Tamil Nadu), built to match the approved composite design across all six pages (`Home`, `About Us`, `Properties`, `Property Details`, `Our Projects`, and `Contact Us`).

## 1. Environment Setup & Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Database Migrations & Demo Data

```bash
python manage.py migrate
python manage.py seed_demo_data
```

## 3. Running the Server

### Django Development Server
```bash
python manage.py runserver 0.0.0.0:8000
```

### AI Studio / Port 3000 Preview Bridge
```bash
npm run dev
```

## 4. Running Tests

```bash
python manage.py test
python manage.py check
```

## 5. Production Deployment Preparation

- Set `DJANGO_DEBUG=False` and provide a strong `DJANGO_SECRET_KEY`.
- Configure `DATABASE_URL=postgres://...` to switch from SQLite to PostgreSQL automatically.
- Run `python manage.py collectstatic --noinput` for WhiteNoise static file serving.
- Serve with Gunicorn (`gunicorn config.wsgi:application --bind 0.0.0.0:8000`).

## 6. Troubleshooting

- **CSRF 403 behind proxy**: Add your domain to `CSRF_TRUSTED_ORIGINS` env var or `APP_URL`.
- **Missing demo listings**: Run `python manage.py seed_demo_data` to re-populate properties, projects, and sample testimonials.
