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
- `SITE_DOMAIN`: optional; defaults to `work2wintechnologies-26hy.vercel.app` and should be the canonical production hostname without `https://`.

## Search indexing

The site publishes its public page sitemap at `https://work2wintechnologies-26hy.vercel.app/sitemap.xml` and crawler rules at `https://work2wintechnologies-26hy.vercel.app/robots.txt`. The sitemap includes the homepage, announcements list and student feedback list. About, courses, leadership and contact are sections of the homepage; course detail pages do not have separate public URLs.

After deployment, submit the sitemap URL in Google Search Console and confirm that the homepage verification meta tag is accepted. Search engines choose when to crawl and index pages, so metadata and a sitemap improve discoverability signals but do not guarantee ranking or indexing.

The website uses WhatsApp and telephone links for direct contact. The registration and enquiry forms email the visitor's name, mobile and WhatsApp numbers, email address, selected course, and message. Resend must accept the sender address before submissions can be delivered.

Courses are static site content. Announcements, student reviews, and the Django admin are not available without a database.
