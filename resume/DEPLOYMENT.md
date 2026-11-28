# Production Deployment Guide

## 1. Environment Variables
Create `resume/.env` from `resume/.env.example` and set:
- `DJANGO_DEBUG=False`
- `DJANGO_SECRET_KEY=<generated 50+ char random key>`
- `DJANGO_ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com`
- `DJANGO_CSRF_TRUSTED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com`
- `GEMINI_API_KEY=<your key>` (optional; falls back to local ATS analysis if unset)

## 2. Install Dependencies
```bash
pip install -r resume/requirements.txt
pip install gunicorn whitenoise psycopg[binary]  # recommended for production PostgreSQL + WSGI
```

## 3. Database & Static Files
```bash
cd resume
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
```

## 4. Run Behind HTTPS Reverse Proxy (Nginx + Gunicorn)
```bash
gunicorn resume.wsgi:application --bind 127.0.0.1:8000 --workers 3
```
Configure Nginx to terminate TLS/HTTPS, pass `X-Forwarded-Proto: https`, and serve `/static/` from `resume/staticfiles/` and `/media/` from `resume/media/`.
