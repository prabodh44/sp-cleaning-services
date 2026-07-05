"""
Django settings for the SP Cleaning Services website.

This project follows a "fat apps, thin config" layout:
    config/                 -> project-wide settings, root URLconf, WSGI/ASGI entrypoints
    apps/core/              -> site-wide settings (business info), home & about pages, shared page content
    apps/services/          -> service categories & sub-services (Epic 3)
    apps/service_areas/     -> suburbs / regions covered (Epic 4)
    apps/gallery/           -> "Our Work" photo gallery (Epic 5)
    apps/quotes/            -> quote request form, contact page, email notifications (Epic 6)

Configuration follows the twelve-factor convention: secrets and environment-specific
values (SECRET_KEY, DEBUG, database, email credentials) are read from environment
variables rather than hard-coded, so the exact same codebase can move from a
developer's laptop to production without code changes. See `.env.example` for the
full list of variables a deployment needs to set.

For more information on this file, see
https://docs.djangoproject.com/en/5.0/topics/settings/
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# BASE_DIR points at the repository root (the folder containing manage.py).
BASE_DIR = Path(__file__).resolve().parent.parent

# Load variables from a local .env file if one exists (developer convenience only;
# in production these should be set as real environment variables by the hosting
# platform, not shipped in a .env file).
load_dotenv(BASE_DIR / ".env")


def env_bool(name, default=False):
    """Read an environment variable as a boolean ('1', 'true', 'yes' -> True)."""
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


# ---------------------------------------------------------------------------
# Core security settings
# ---------------------------------------------------------------------------

# SECURITY WARNING: keep the secret key used in production secret!
# A fallback is provided ONLY so the project runs immediately after cloning for
# local development. Production deployments MUST set DJANGO_SECRET_KEY.
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-dev-only-key-change-me-before-deploying",
)

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = env_bool("DJANGO_DEBUG", default=True)

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]

# ---------------------------------------------------------------------------
# Application definition
# ---------------------------------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Project apps (see docstring above for what each one owns)
    "apps.core",
    "apps.services",
    "apps.service_areas",
    "apps.gallery",
    "apps.quotes",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Project-level templates (base.html, includes/) live in /templates.
        # Each app also has its own templates/<app_name>/ directory which
        # APP_DIRS picks up automatically.
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # Makes `site_settings` (business name, phone, email, logo, ...)
                # available in every template without passing it from each view.
                "apps.core.context_processors.site_settings",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
# SQLite is used out of the box so the project runs with zero setup. For a real
# deployment, set DATABASE_URL-style env vars or swap this block for Postgres.

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# ---------------------------------------------------------------------------
# Password validation
# ---------------------------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------------------------
# Internationalization
# ---------------------------------------------------------------------------

LANGUAGE_CODE = "en-au"  # Australian English (spelling: "organise", "colour", etc. in copy)
TIME_ZONE = "Australia/Sydney"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Static & media files
# ---------------------------------------------------------------------------
# Static = CSS/JS/theme assets shipped with the code.
# Media   = user-uploaded content (logo, hero photo, gallery photos) added via
#           the Django admin -- this is what makes the "Full CMS" requirement work.

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"  # populated by `collectstatic` for production

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Authentication redirects (used by the admin login flow, US-7.1)
# ---------------------------------------------------------------------------

LOGIN_URL = "/admin/login/"
LOGIN_REDIRECT_URL = "/admin/"

# django.contrib.messages uses the tag "error" for its ERROR level, but
# Bootstrap's alert class is "alert-danger" -- remap so templates/includes/
# messages.html (`alert-{{ message.tags }}`) always renders a real Bootstrap
# alert class.
from django.contrib.messages import constants as message_constants  # noqa: E402

MESSAGE_TAGS = {
    message_constants.ERROR: "danger",
}

# ---------------------------------------------------------------------------
# Email (US-6.2 quote notification, US-6.3 visitor confirmation)
# ---------------------------------------------------------------------------
# In development (DEBUG=True) and when no SMTP host is configured, email is
# printed to the console instead of actually being sent, so the quote form can
# be tested without a real mail server. Set EMAIL_HOST in the environment to
# switch to real SMTP delivery (e.g. via the hosting provider, SendGrid, etc.).

EMAIL_HOST = os.environ.get("EMAIL_HOST", "")

if EMAIL_HOST:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", default=True)
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# The address quote notifications are sent TO (the business's inbox).
QUOTE_NOTIFICATION_EMAIL = os.environ.get(
    "QUOTE_NOTIFICATION_EMAIL", "info@spcleaningservices.com.au"
)
# The address system emails are sent FROM.
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "no-reply@spcleaningservices.com.au")
SERVER_EMAIL = DEFAULT_FROM_EMAIL

# ---------------------------------------------------------------------------
# Logging (US-6.2 acceptance criteria: a failed notification email must be
# logged rather than silently disappearing, since there is no leads dashboard)
# ---------------------------------------------------------------------------

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{asctime}] {levelname} {name}: {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
        "file": {
            "class": "logging.FileHandler",
            "filename": BASE_DIR / "logs" / "quote_emails.log",
            "formatter": "verbose",
        },
    },
    "loggers": {
        # Used by apps/quotes/emails.py for every notification/confirmation
        # send attempt, success or failure.
        "apps.quotes": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

# Make sure the log directory exists before the FileHandler tries to open it.
os.makedirs(BASE_DIR / "logs", exist_ok=True)

# ---------------------------------------------------------------------------
# Production security hardening (US-8.2: HTTPS/SSL)
# ---------------------------------------------------------------------------
# These only take effect when DEBUG=False, so local development over plain
# http://localhost keeps working. An SSL certificate itself is provisioned by
# the hosting platform (e.g. a managed host's automatic Let's Encrypt cert, or
# a reverse proxy like Nginx/Caddy) -- Django cannot issue a certificate, it
# can only enforce that the site is *used* securely once one is in place.

if not DEBUG:
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", default=True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30  # 30 days
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    # If the app sits behind a reverse proxy that terminates TLS (common on
    # most hosts), tell Django to trust its X-Forwarded-Proto header.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
