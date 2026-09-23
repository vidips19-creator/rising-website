"""
Django settings for the RisingCompute marketing site.

All sensitive / environment-specific values come from a `.env` file
(see `.env.example`) and are loaded via python-decouple. On Vercel the same
names are read from the project's Environment Variables.
"""
from __future__ import annotations

import os
from pathlib import Path

import dj_database_url
from decouple import Csv, config

BASE_DIR = Path(__file__).resolve().parent.parent

# True when running inside a Vercel serverless function (Vercel sets VERCEL=1).
# Several settings below have to differ there: the filesystem is read-only
# apart from /tmp, and every request may land on a fresh, short-lived instance.
IS_SERVERLESS = os.environ.get("VERCEL") == "1"

# --------------------------------------------------------------------------- #
# Core
# --------------------------------------------------------------------------- #
SECRET_KEY = config("DJANGO_SECRET_KEY", default="dev-insecure-key-change-me")
DEBUG = config("DJANGO_DEBUG", default=False, cast=bool)

ALLOWED_HOSTS = config(
    "DJANGO_ALLOWED_HOSTS",
    default="backend.risingcompute.in,localhost,127.0.0.1",
    cast=Csv(),
)
# Every Vercel deployment is also reachable on <project>.vercel.app and on a
# per-commit preview host. Without these, Django answers 400 DisallowedHost on
# the .vercel.app domains even when the custom domain works.
ALLOWED_HOSTS += [".vercel.app"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "edgecomputing",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # third-party
    "rest_framework",
    "corsheaders",
    # local
    "api",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "risingcompute.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "risingcompute.wsgi.application"

# --------------------------------------------------------------------------- #
# Database (PostgreSQL via DATABASE_URL — see DATABASE_SETUP.md)
# --------------------------------------------------------------------------- #
# On serverless, connections must NOT be reused across invocations: each idle
# instance would pin a Postgres connection and quickly exhaust the server's
# connection limit. Persistent connections stay on for long-running gunicorn
# deploys, where they are a real win.
def _resolve_database_url() -> str:
    """
    Find the Postgres URL, whatever the host chose to call it.

    Vercel's Neon integration lets you set a prefix for the variables it
    injects, and then everything arrives as RISINGCOMPUTE_DATABASE_URL,
    RISINGCOMPUTE_POSTGRES_URL and so on -- the plain DATABASE_URL Django
    expects is simply absent, and the app silently falls back to localhost.

    Resolving the prefixed name here (rather than hand-copying the value into
    a second variable) means a Neon password rotation, which rewrites the
    integration's variables, doesn't quietly leave a stale copy behind.
    """
    for name in ("DATABASE_URL", "POSTGRES_URL"):
        value = config(name, default="")
        if value:
            return value

    # Suffixes are matched exactly, so the pooled URL wins over variants like
    # <PREFIX>_POSTGRES_URL_NO_SSL / _NON_POOLING that we don't want here.
    for suffix in ("_DATABASE_URL", "_POSTGRES_URL"):
        for key, value in sorted(os.environ.items()):
            if key.endswith(suffix) and value:
                return value

    return "postgres://risingcompute:risingcompute@127.0.0.1:5432/risingcompute"


DATABASE_URL = _resolve_database_url()

DATABASES = {
    # parse(), not config(): config() re-reads os.environ["DATABASE_URL"]
    # itself and would ignore the URL resolved above -- and an empty-but-set
    # DATABASE_URL makes it return {}, i.e. no database at all.
    "default": dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=0 if IS_SERVERLESS else 600,
        # Managed Postgres (Neon, Supabase, RDS...) requires TLS.
        ssl_require=config("DATABASE_SSL_REQUIRE", default=IS_SERVERLESS, cast=bool),
    ),
}

# Neon and Supabase hand out a *pooled* URL by default (PgBouncer in
# transaction mode, hostname ...-pooler...). A transaction pooler hands each
# statement to whichever backend is free, so a server-side cursor opened by
# one statement isn't there for the next -- Django has to stop using them.
_IS_POOLED = "-pooler" in DATABASE_URL or "pgbouncer" in DATABASE_URL
DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = config(
    "DISABLE_SERVER_SIDE_CURSORS", default=_IS_POOLED, cast=bool
)

# --------------------------------------------------------------------------- #
# Auth, i18n, static
# --------------------------------------------------------------------------- #
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-in"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
# The deployment bundle is read-only on Vercel, so collectstatic has to write
# somewhere writable; wsgi.py fills this on cold start.
STATIC_ROOT = Path("/tmp/staticfiles") if IS_SERVERLESS else BASE_DIR / "staticfiles"

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}
# A missing manifest entry should degrade to an unhashed URL rather than raise
# a 500 on every admin page. (The Vercel build runs collectstatic; this is the
# seatbelt for when it does not.)
WHITENOISE_MANIFEST_STRICT = False

# Uploaded files (job-application CVs). The serverless filesystem is read-only
# apart from /tmp, so writes must go there or the request 500s.
# NOTE: /tmp is ephemeral -- see README for wiring a real blob store if CVs
# need to be retained.
MEDIA_URL = "media/"
MEDIA_ROOT = Path("/tmp/media") if IS_SERVERLESS else BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --------------------------------------------------------------------------- #
# DRF
# --------------------------------------------------------------------------- #
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "DEFAULT_PARSER_CLASSES": [
        "rest_framework.parsers.JSONParser",
        "rest_framework.parsers.MultiPartParser",
        "rest_framework.parsers.FormParser",
    ],
    # This is a public, read-mostly marketing API: no login, no session, and so
    # no CSRF token to exchange. Leaving SessionAuthentication on would make
    # DRF enforce CSRF on POSTs from any browser that happens to be carrying a
    # Django admin session cookie.
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    # Throttle the write endpoints only. A global anon throttle also counted
    # every content GET -- one page view costs 3 requests, so a shared office
    # IP hit 429 after a handful of visits.
    "DEFAULT_THROTTLE_RATES": {
        "contact": config("THROTTLE_CONTACT", default="20/hour"),
        "newsletter": config("THROTTLE_NEWSLETTER", default="20/hour"),
        "apply": config("THROTTLE_APPLY", default="10/hour"),
    },
}

# --------------------------------------------------------------------------- #
# CORS -- Vue dev server on :5173, production domain, Vercel preview deploys
# --------------------------------------------------------------------------- #
CORS_ALLOWED_ORIGINS = config(
    "CORS_ALLOWED_ORIGINS",
    default=(
        "https://risingcompute.in,https://www.risingcompute.in,"
        "https://rising-web-frontend.vercel.app,"
        "http://localhost:5173,http://127.0.0.1:5173,"
        # :4173 is the preview server the prerender step boots at build time.
        # A production bundle calls the API at its absolute origin, so the
        # prerendering browser is cross-origin and needs this entry -- without
        # it every prerendered page bakes in a failed-to-load shell instead of
        # real content, which is what crawlers would then index.
        "http://localhost:4173,http://127.0.0.1:4173"
    ),
    cast=Csv(),
)
# Vercel gives every branch/commit its own preview host
# (rising-web-frontend-git-<branch>-<scope>.vercel.app), which cannot be
# enumerated ahead of time.
CORS_ALLOWED_ORIGIN_REGEXES = [
    r"^https://rising-web-frontend[a-z0-9-]*\.vercel\.app$",
]
# The SPA sends no cookies or auth headers -- keep credentials off so a stray
# origin can never read an authenticated response.
CORS_ALLOW_CREDENTIALS = False

# CSRF_TRUSTED_ORIGINS is required (Django 4+) for any admin/API POST made
# over HTTPS through a reverse proxy -- without it, the CSRF check rejects
# the request before it reaches the view.
CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS",
    default=(
        "https://risingcompute.in,https://www.risingcompute.in,"
        "https://rising-web-frontend.vercel.app"
    ),
    cast=Csv(),
)
# Needed to log into Django admin on the *.vercel.app host.
CSRF_TRUSTED_ORIGINS += ["https://*.vercel.app"]

# --------------------------------------------------------------------------- #
# Email (form submission notifications)
# --------------------------------------------------------------------------- #
NOTIFY_EMAIL_TO = config("NOTIFY_EMAIL_TO", default="contact@risingcompute.in")
DEFAULT_FROM_EMAIL = config(
    "DEFAULT_FROM_EMAIL", default="noreply@risingcompute.in"
)
EMAIL_BACKEND = config(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.console.EmailBackend",
)

# --------------------------------------------------------------------------- #
# Logging -- send tracebacks to stdout so they land in `vercel logs` instead
# of vanishing behind an opaque 500 page.
# --------------------------------------------------------------------------- #
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "[{levelname}] {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "django.request": {
            "handlers": ["console"],
            "level": "ERROR",
            "propagate": False,
        },
    },
}

# --------------------------------------------------------------------------- #
# Security hardening for production
# --------------------------------------------------------------------------- #
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    # Vercel already terminates TLS and redirects http->https at the edge, so
    # Django's own redirect is redundant there and risks a loop if the
    # forwarded-proto header is ever missing.
    SECURE_SSL_REDIRECT = config(
        "SECURE_SSL_REDIRECT", default=not IS_SERVERLESS, cast=bool
    )
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30  # 30 days; raise to 1 year once stable
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"
    MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
