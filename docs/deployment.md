# StageFlow — Deployment Guide

## 1. Runtime

- Python 3.12
- Django 5.2 LTS
- PostgreSQL 14 or newer
- Waitress WSGI server
- A TLS-terminating reverse proxy or load balancer for public HTTPS
- A private persistent volume for uploaded documents

SQLite is intended for local development and tests. Production startup requires
the PostgreSQL backend.

## 2. Local Development

From Windows PowerShell:

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The local `.env.example` uses SQLite and Django's console email backend. Never
use those development defaults in production.

## 3. Production Environment

Set environment variables through the hosting platform's secret/configuration
manager. Do not commit production `.env` files or credentials.

| Variable | Production configuration |
|---|---|
| `DJANGO_ENV` | `production` |
| `DJANGO_SECRET_KEY` | Random secret, at least 50 characters |
| `DJANGO_DEBUG` | `False` (this is also the production default) |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated public hostnames, without schemes |
| `DB_ENGINE` | `django.db.backends.postgresql` |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` | PostgreSQL provider credentials |
| `DB_PORT` | Provider port, normally `5432` |
| `DB_SSLMODE` | Provider-recommended TLS mode, often `require` |
| `EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` or a trusted provider backend |
| `EMAIL_HOST`, `EMAIL_PORT` | SMTP endpoint |
| `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP credentials, if required |
| `EMAIL_USE_TLS`, `EMAIL_USE_SSL` | Configure exactly one transport mode |
| `DEFAULT_FROM_EMAIL` | Verified sender address |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated HTTPS origins when needed |

Production startup fails when the secret, hosts, PostgreSQL credentials, or
non-console email backend is missing. SMTP also requires an explicit host and
sender. The console backend must remain limited to development because password
reset messages contain tokenized links.

Generate a secret locally and place the result directly into the hosting
platform's secret manager:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

If TLS terminates at a reverse proxy, set
`DJANGO_SECURE_PROXY_SSL_HEADER=HTTP_X_FORWARDED_PROTO,https` only when that
proxy removes any client-supplied forwarded-protocol header and writes its own.
Do not trust forwarded headers when application ports are directly exposed.

The production HSTS policy uses a one-year lifetime and includes subdomains and
the preload directive. Confirm every subdomain is HTTPS-ready before exposing
the application under that policy.

## 4. Release Procedure

Run these commands from the release environment after installing the project
requirements and configuring environment variables:

```powershell
python manage.py check --deploy
python manage.py makemigrations --check --dry-run
python manage.py test
python manage.py migrate
python manage.py collectstatic --noinput
```

Do not create schema migrations during deployment. Commit and review model
migrations in source control before release. Back up PostgreSQL and the private
upload volume before destructive schema or storage operations.

## 5. WSGI, Static Files, and Private Uploads

Start the WSGI application behind a trusted TLS reverse proxy:

```powershell
waitress-serve --listen=127.0.0.1:8000 stageflow.wsgi:application
```

Bind the WSGI server to a private interface and allow only the proxy to reach
it. Serve `STATIC_ROOT` through the platform's static-file service, CDN, or
reverse proxy after `collectstatic`.

`MEDIA_ROOT` contains private CVs, application documents, and internship
reports. Do not expose it through a public `/media/` route or copy it into
`STATIC_ROOT`. Application download endpoints perform authentication and
ownership checks before opening these files. Persist and back up the media
volume, and restrict filesystem access to the application service account.

## 6. Post-Deployment Verification

1. Confirm the application loads over HTTPS and HTTP redirects to HTTPS.
2. Verify secure session and CSRF cookies in the browser.
3. Confirm the admin dashboard and role-specific pages are accessible only to
   authorized accounts.
4. Verify account activation, company verification, and application actions.
5. Test password-reset delivery using the configured email provider.
6. Confirm static assets load and private uploads cannot be fetched directly.
7. Verify PostgreSQL backups, upload backups, and activity-log retention.

This repository's automated checks do not connect to a production PostgreSQL
instance, SMTP provider, reverse proxy, or object/file-storage service. Verify
those integrations in the target environment before accepting production
traffic.
