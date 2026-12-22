import os
from pathlib import Path
from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        raise RuntimeError("DJANGO_SECRET_KEY is required in production")
    local = BASE_DIR / ".local"
    local.mkdir(exist_ok=True)
    key_file = local / "django-secret.key"
    try:
        with key_file.open("x") as file:
            file.write(get_random_secret_key())
    except FileExistsError:
        pass
    SECRET_KEY = key_file.read_text()
SITE_URL = os.environ.get("SITE_URL", "https://trailhatch.ahmershah.dev").rstrip("/")
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,trailhatch.ahmershah.dev").split(",")
CSRF_TRUSTED_ORIGINS = [SITE_URL]
CSRF_FAILURE_VIEW = 'journeys.views.error403'
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
    "django.contrib.messages", "django.contrib.staticfiles", "rest_framework", "journeys",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware", "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.gzip.GZipMiddleware", "journeys.middleware.SecurityHeaders",
    "django.contrib.sessions.middleware.SessionMiddleware", "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware", "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware", "journeys.middleware.AdminThrottle", "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "trailhatch.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request", "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages", "journeys.context.site_context",
    ]},
}]
WSGI_APPLICATION = "trailhatch.wsgi.application"
if os.environ.get("MYSQL_DATABASE"):
    DATABASES = {"default": {"ENGINE": "django.db.backends.mysql",
        "NAME": os.environ["MYSQL_DATABASE"], "USER": os.environ["MYSQL_USER"],
        "PASSWORD": os.environ["MYSQL_PASSWORD"], "HOST": os.environ.get("MYSQL_HOST", "localhost"),
        "PORT": os.environ.get("MYSQL_PORT", "3306"), "OPTIONS": {"charset": "utf8mb4",
        "init_command": "SET sql_mode='STRICT_TRANS_TABLES'"},
    }}
else:
    if not DEBUG:
        raise RuntimeError("Configure MySQL for production")
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": os.environ.get('DJANGO_SQLITE_PATH', BASE_DIR / 'db.sqlite3'), "OPTIONS": {"timeout": 20}}}
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_TZ = True
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
            "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"}}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "trips"
LOGOUT_REDIRECT_URL = "home"
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_HTTPONLY = CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = CSRF_COOKIE_SAMESITE = "Lax"
SECURE_SSL_REDIRECT = not DEBUG
if os.environ.get('DJANGO_TRUST_HTTPS_PROXY') == '1':
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_HSTS_SECONDS = 31536000 if not DEBUG else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = SECURE_HSTS_PRELOAD = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
DATA_UPLOAD_MAX_MEMORY_SIZE = 128 * 1024
EMAIL_TRANSPORT = os.environ.get('TRAILHATCH_EMAIL_TRANSPORT', 'local' if DEBUG else 'resend')
RESEND_API_KEY = os.environ.get('RESEND_API_KEY', '')
RESEND_FROM_EMAIL = os.environ.get('RESEND_FROM_EMAIL', '')
CONTACT_INBOX = os.environ.get('CONTACT_INBOX', 'support@trailhatch.local' if DEBUG else '')
EMAIL_BACKEND = 'django.core.mail.backends.filebased.EmailBackend'
EMAIL_FILE_PATH = BASE_DIR / '.local' / 'mail'
CAPTCHA_MODE = os.environ.get('TRAILHATCH_CAPTCHA_MODE', 'local' if DEBUG else 'v3')
RECAPTCHA_SITE_KEY = os.environ.get('RECAPTCHA_SITE_KEY', '')
RECAPTCHA_SECRET_KEY = os.environ.get('RECAPTCHA_SECRET_KEY', '')
RECAPTCHA_HOSTNAMES = tuple(host.strip().lower() for host in os.environ.get('RECAPTCHA_HOSTNAMES', 'trailhatch.ahmershah.dev').split(',') if host.strip())
RECAPTCHA_MIN_SCORE = float(os.environ.get('RECAPTCHA_MIN_SCORE', '0.5'))
if CAPTCHA_MODE not in {'local', 'v2', 'v3'} or EMAIL_TRANSPORT not in {'local', 'resend'}:
    raise RuntimeError('Unknown email or CAPTCHA configuration')
if not 0 <= RECAPTCHA_MIN_SCORE <= 1:
    raise RuntimeError('RECAPTCHA_MIN_SCORE must be between 0 and 1')
if not DEBUG and (CAPTCHA_MODE == 'local' or EMAIL_TRANSPORT == 'local'):
    raise RuntimeError('Local security adapters cannot run in production')
REST_FRAMEWORK = {"DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
                  "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
                  "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"]}
