# Work2Win Training Website

This is a Django website for publishing Work2Win courses, announcements, registration enquiries and approved student testimonials. Content is managed through Django Admin and the default SQLite database (`db.sqlite3`).

## Run locally

```text
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py createsuperuser
.venv\Scripts\python manage.py runserver
```

Open the public site at `http://127.0.0.1:8000/` and administration at `http://127.0.0.1:8000/admin/`.

## Admin workflow

1. Create and publish courses.
2. Create and schedule announcements.
3. Review and update registration enquiries.
4. Manage and approve student testimonials.

## Deploy to Vercel

Import this repository in Vercel and keep the project root set to the repository root. Vercel detects the Django app from `manage.py`, installs `requirements.txt`, and collects static files during the build.

Add these Production environment variables in **Project Settings → Environment Variables**:

- `SECRET_KEY`: a long, random Django secret.
- `DEBUG`: `0`.
- `DATABASE_URL`: a PostgreSQL connection URL. SQLite is not persistent on Vercel.
- `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, and `SUPABASE_STORAGE_BUCKET`: configure these to store uploads persistently. The storage bucket must be public for uploaded images and videos to display.
- `ALLOWED_HOSTS`: optional comma-separated custom domains. Vercel `*.vercel.app` hosts are allowed by default.
- `CSRF_TRUSTED_ORIGINS`: optional comma-separated HTTPS origins for custom domains, such as `https://www.example.com`.

After setting the database URL, apply migrations from a trusted machine with the project environment configured:

```text
python manage.py migrate
```

Then redeploy. Create an admin account with `python manage.py createsuperuser` against the same database. Do not put production secrets in the repository or commit `.env`.

Vercel serves static assets through its CDN. The Django function filesystem is temporary, so use PostgreSQL for application data and Supabase Storage for uploaded media.

## Verification

```text
.venv\Scripts\python manage.py test
.venv\Scripts\python manage.py check
```
