import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DJANGO_ENV = os.getenv("DJANGO_ENV", "development").lower()

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if DJANGO_ENV == "production":
        raise RuntimeError("DJANGO_SECRET_KEY is required in production.")
    SECRET_KEY = "django-insecure-local-development-key-change-before-deployment"
if DJANGO_ENV == "production" and len(SECRET_KEY) < 50:
    raise RuntimeError("DJANGO_SECRET_KEY must contain at least 50 characters in production.")

DEBUG = os.getenv(
    "DJANGO_DEBUG",
    "False" if DJANGO_ENV == "production" else "True",
).lower() in {"1", "true", "yes"}
if DJANGO_ENV == "production" and DEBUG:
    raise RuntimeError("DJANGO_DEBUG must be False in production.")

allowed_hosts_setting = os.getenv("DJANGO_ALLOWED_HOSTS")
ALLOWED_HOSTS = [
    host.strip()
    for host in (allowed_hosts_setting or "127.0.0.1,localhost").split(",")
    if host.strip()
]
if DJANGO_ENV == "production" and (
    not allowed_hosts_setting or not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS
):
    raise RuntimeError("DJANGO_ALLOWED_HOSTS must be configured in production.")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts.apps.AccountsConfig",
    "students.apps.StudentsConfig",
    "companies.apps.CompaniesConfig",
    "internships.apps.InternshipsConfig",
    "applications.apps.ApplicationsConfig",
    "supervision.apps.SupervisionConfig",
    "notifications.apps.NotificationsConfig",
    "core.apps.CoreConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "core.middleware.ActivityLogMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "stageflow.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "notifications.context_processors.unread_notification_count",
            ],
        },
    },
]

WSGI_APPLICATION = "stageflow.wsgi.application"

DATABASE_ENGINE = os.getenv("DB_ENGINE", "django.db.backends.sqlite3")
if DJANGO_ENV == "production" and DATABASE_ENGINE != "django.db.backends.postgresql":
    raise RuntimeError("DB_ENGINE must use PostgreSQL in production.")

if DATABASE_ENGINE == "django.db.backends.postgresql":
    if DJANGO_ENV == "production" and not all(
        os.getenv(name)
        for name in ("DB_NAME", "DB_USER", "DB_PASSWORD", "DB_HOST")
    ):
        raise RuntimeError("DB_NAME, DB_USER, DB_PASSWORD, and DB_HOST are required in production.")
    DATABASES = {
        "default": {
            "ENGINE": DATABASE_ENGINE,
            "NAME": os.getenv("DB_NAME", "stageflow"),
            "USER": os.getenv("DB_USER", "stageflow"),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "127.0.0.1"),
            "PORT": os.getenv("DB_PORT", "5432"),
            "CONN_MAX_AGE": int(os.getenv("DB_CONN_MAX_AGE", "60")),
        }
    }
    if os.getenv("DB_SSLMODE"):
        DATABASES["default"]["OPTIONS"] = {"sslmode": os.environ["DB_SSLMODE"]}
elif DATABASE_ENGINE == "django.db.backends.sqlite3":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / os.getenv("SQLITE_NAME", "db.sqlite3"),
        }
    }
else:
    raise RuntimeError(f"Unsupported DB_ENGINE: {DATABASE_ENGINE}")

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = os.getenv("TIME_ZONE", "UTC")
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "core:home"
LOGOUT_REDIRECT_URL = "core:home"

EMAIL_BACKEND = os.getenv(
    "EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend",
)
EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "25"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "False").lower() in {"1", "true", "yes"}
EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL", "False").lower() in {"1", "true", "yes"}
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "StageFlow <no-reply@localhost>")
EMAIL_TIMEOUT = int(os.getenv("EMAIL_TIMEOUT", "10"))
if EMAIL_USE_TLS and EMAIL_USE_SSL:
    raise RuntimeError("EMAIL_USE_TLS and EMAIL_USE_SSL cannot both be enabled.")
if (
    DJANGO_ENV == "production"
    and EMAIL_BACKEND == "django.core.mail.backends.console.EmailBackend"
):
    raise RuntimeError("Configure a non-console EMAIL_BACKEND in production.")
if (
    DJANGO_ENV == "production"
    and EMAIL_BACKEND == "django.core.mail.backends.smtp.EmailBackend"
    and not all(os.getenv(name) for name in ("EMAIL_HOST", "DEFAULT_FROM_EMAIL"))
):
    raise RuntimeError("EMAIL_HOST and DEFAULT_FROM_EMAIL are required for production SMTP.")

FILE_UPLOAD_MAX_MEMORY_SIZE = int(os.getenv("FILE_UPLOAD_MAX_MEMORY_SIZE", str(5 * 1024 * 1024)))
DATA_UPLOAD_MAX_MEMORY_SIZE = int(os.getenv("DATA_UPLOAD_MAX_MEMORY_SIZE", str(10 * 1024 * 1024)))

if DJANGO_ENV == "production":
    SECURE_SSL_REDIRECT = os.getenv("SECURE_SSL_REDIRECT", "True").lower() in {"1", "true", "yes"}
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"
    CSRF_TRUSTED_ORIGINS = [
        origin.strip()
        for origin in os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",")
        if origin.strip()
    ]
    proxy_ssl_header = os.getenv("DJANGO_SECURE_PROXY_SSL_HEADER")
    if proxy_ssl_header:
        try:
            header_name, header_value = proxy_ssl_header.split(",", maxsplit=1)
        except ValueError as exc:
            raise RuntimeError(
                "DJANGO_SECURE_PROXY_SSL_HEADER must contain a header and value separated by a comma."
            ) from exc
        header_name = header_name.strip()
        header_value = header_value.strip()
        if not header_name or not header_value:
            raise RuntimeError(
                "DJANGO_SECURE_PROXY_SSL_HEADER must contain a non-empty header and value."
            )
        SECURE_PROXY_SSL_HEADER = (header_name, header_value)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
