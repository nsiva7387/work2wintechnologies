# Work2Win Training Website

This Django site is designed to run on Vercel without an external database. Course details are part of the site, and public enquiries are emailed directly to `work2wintechnologies@gmail.com`. Form submissions are not stored by the website.

## Run locally

Copy `.env.example` to `.env` and fill in the Resend API key and verified sender address. The settings load `.env` locally; environment variables configured in Vercel take precedence.

```text
.venv\Scripts\python manage.py runserver
```

## Deploy to Vercel

Import the repository with the project root set to the repository root. Vercel detects the Django project from `manage.py` and collects static assets during deployment.

Set these Production environment variables in **Project Settings → Environment Variables**:

- `SECRET_KEY`: a long, random Django secret.
- `DEBUG`: `0`.
- `RESEND_API_KEY`: an API key from Resend.
- `FROM_EMAIL`: preferably a sender address verified in Resend, for example `Work2Win Technologies <website@your-verified-domain.com>`. Gmail sender addresses automatically fall back to Resend's test sender.
- `ADMIN_EMAIL`: optional; defaults to `work2wintechnologies@gmail.com`.

The website uses WhatsApp and telephone links for direct contact. The registration and enquiry forms email the visitor's name, mobile and WhatsApp numbers, email address, selected course, and message. Resend must accept the sender address before submissions can be delivered.

Courses are static site content. Announcements, student reviews, and the Django admin are not available without a database.
