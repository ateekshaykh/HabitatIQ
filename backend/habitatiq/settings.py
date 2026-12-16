import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env in project root (only if exists and not on Render)
# On Render, environment variables are set directly, so we skip .env loading
env_path = BASE_DIR.parent / '.env'
if env_path.exists() and not os.environ.get('RENDER'):  # Skip on Render (detected by RENDER env var)
    load_dotenv(env_path)

def _env_list(name):
    return [item.strip() for item in os.environ.get(name, '').split(',') if item.strip()]


# Debug is opt-in: anything other than DJANGO_DEBUG=True runs in production mode.
DEBUG = os.environ.get('DJANGO_DEBUG', 'False') == 'True'

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', '')
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured('DJANGO_SECRET_KEY must be set when DJANGO_DEBUG is not True.')
    SECRET_KEY = 'insecure-default-key-for-dev'

if DEBUG:
    ALLOWED_HOSTS = _env_list('DJANGO_ALLOWED_HOSTS') or ['*']
else:
    ALLOWED_HOSTS = _env_list('DJANGO_ALLOWED_HOSTS')
    if '*' in ALLOWED_HOSTS:
        raise ImproperlyConfigured('DJANGO_ALLOWED_HOSTS must list explicit hosts, not "*", in production.')
    # Render health checks and internal routing use the platform hostname
    ALLOWED_HOSTS.append('.onrender.com')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'core',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'habitatiq.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'habitatiq.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
# Only use PostgreSQL if USE_POSTGRES is explicitly set to 'true'
# This ensures SQLite is the default (safer for deployments without Supabase configured)
if os.environ.get('USE_POSTGRES', '').lower() == 'true':
    from urllib.parse import quote_plus
    db_password = os.environ.get('POSTGRES_PASSWORD', '')
    encoded_password = quote_plus(db_password)
    
    DATABASES['default'] = {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('POSTGRES_DB', 'habitatiq'),
        'USER': os.environ.get('POSTGRES_USER', 'postgres'),
        'PASSWORD': encoded_password,
        'HOST': os.environ.get('POSTGRES_HOST', 'localhost'),
        'PORT': os.environ.get('POSTGRES_PORT', '5432'),
    }

if not DEBUG and 'sqlite' in DATABASES['default']['ENGINE'] and os.environ.get('ALLOW_SQLITE_IN_PRODUCTION', '') != 'True':
    # Hosting platforms erase the container's files on every restart and deploy, which would delete all saved data.
    raise ImproperlyConfigured(
        'Production needs PostgreSQL: set USE_POSTGRES=true (exactly) with the POSTGRES_* variables. '
        'Set ALLOW_SQLITE_IN_PRODUCTION=True only if you really want a disposable SQLite file.'
    )

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static'] if (BASE_DIR / 'static').exists() else []

# Whitenoise for serving static files in production
if not DEBUG:
    MIDDLEWARE = [
        'whitenoise.middleware.WhiteNoiseMiddleware',
    ] + MIDDLEWARE

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Where the Django admin lives. Set ADMIN_URL to something unguessable in production (e.g. "manage-7f3k2/");
# the default is the well-known address that scanners probe.
ADMIN_URL = os.environ.get('ADMIN_URL', 'admin/').strip('/') + '/'

if not DEBUG:
    # The platform's proxy terminates TLS and tells us the original scheme (Render sets X-Forwarded-Proto).
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = os.environ.get('DJANGO_SECURE_SSL_REDIRECT', 'True') == 'True'
    # Health checks and uptime monitors may call over plain HTTP from inside the platform; never redirect them.
    SECURE_REDIRECT_EXEMPT = [r'^api/health/?$']
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    # Browsers remember "HTTPS only" for this long. Lower it (e.g. 3600) while first rolling out HTTPS, since
    # a browser cannot go back to HTTP for the whole period once it has seen the header.
    SECURE_HSTS_SECONDS = int(os.environ.get('DJANGO_HSTS_SECONDS', str(60 * 60 * 24 * 365)))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = os.environ.get('DJANGO_HSTS_INCLUDE_SUBDOMAINS', 'False') == 'True'
    SECURE_HSTS_PRELOAD = os.environ.get('DJANGO_HSTS_PRELOAD', 'False') == 'True'

# The API authenticates with a bearer token header, not cookies, so credentialed CORS is not needed.
CORS_ALLOW_CREDENTIALS = False
if DEBUG:
    CORS_ALLOW_ALL_ORIGINS = True
else:
    # Exact origins, e.g. https://habitatiq.vercel.app
    CORS_ALLOWED_ORIGINS = _env_list('CORS_ALLOWED_ORIGINS')
    # Optional patterns, e.g. ^https://habitatiq-.*\.vercel\.app$ for preview deployments
    CORS_ALLOWED_ORIGIN_REGEXES = _env_list('CORS_ALLOWED_ORIGIN_REGEXES')

# URL settings
APPEND_SLASH = False

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [],
    'DEFAULT_PERMISSION_CLASSES': ['core.auth.HasAccessToken'],
    'DEFAULT_THROTTLE_RATES': {
        'access_code': os.environ.get('ACCESS_CODE_THROTTLE', '10/min'),
        'chat_burst': os.environ.get('CHAT_THROTTLE_BURST', '20/min'),
        'chat_daily': os.environ.get('CHAT_THROTTLE_DAILY', '300/day'),
        'city_data': os.environ.get('CITY_DATA_THROTTLE', '60/min'),
        'compare': os.environ.get('COMPARE_THROTTLE', '20/min'),
    },
    # Number of trusted reverse proxies in front of the app (Render adds one). Throttles read the
    # client IP from X-Forwarded-For using this count, so clients cannot dodge limits by spoofing it.
    'NUM_PROXIES': int(os.environ.get('THROTTLE_NUM_PROXIES', '0' if DEBUG else '1')),
}

OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
OPENAI_MODEL = os.environ.get('OPENAI_MODEL', 'gpt-4')
AI_PROVIDER = os.environ.get('AI_PROVIDER', 'rule_based')

# TypeSafe's Jev reads chat messages (intent, metric, follow-up) when switched on; see services/jev_client.py.
# Off unless asked for, because visitors' messages are sent to TypeSafe. Never on during tests, so they cannot
# call out with a developer's real key.
TYPESAFE_API_KEY = os.environ.get('TYPESAFE_API_KEY', '')
JEV_ENABLED = os.environ.get('JEV_ENABLED', 'False') == 'True' and sys.argv[1:2] != ['test']

# Saved chat messages and comparisons older than this many days are deleted by `manage.py purge_old_data`.
DATA_RETENTION_DAYS = int(os.environ.get('DATA_RETENTION_DAYS', '90'))

# Access code for app protection (empty = no protection)
ACCESS_CODE = os.environ.get('ACCESS_CODE', '')
# Lifetime of tokens issued after a correct access code (seconds, default 7 days)
ACCESS_TOKEN_MAX_AGE = int(os.environ.get('ACCESS_TOKEN_MAX_AGE', 60 * 60 * 24 * 7))

# Open-Meteo API configuration (free tier — no API key required)
WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY', '')
AQI_API_KEY = os.environ.get('AQI_API_KEY', '')
OPEN_METEO_WEATHER_URL = os.environ.get(
    'OPEN_METEO_WEATHER_URL', 'https://api.open-meteo.com/v1/forecast'
)
OPEN_METEO_AQI_URL = os.environ.get(
    'OPEN_METEO_AQI_URL', 'https://air-quality-api.open-meteo.com/v1/air-quality'
)
# Send the app's own log lines (which source supplied live data, fetch failures) to the console, so they show in Render.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'loggers': {
        'services': {
            'handlers': ['console'],
            'level': os.environ.get('APP_LOG_LEVEL', 'INFO'),
            'propagate': False,
        },
    },
}

# Fallback used when Open-Meteo refuses: WAQI (aqicn.org), needs a free token in AQI_API_KEY
WAQI_API_URL = os.environ.get('WAQI_API_URL', 'https://api.waqi.info')
EXTERNAL_API_TIMEOUT = int(os.environ.get('EXTERNAL_API_TIMEOUT', '10'))
METRICS_REFRESH_THRESHOLD_HOURS = int(os.environ.get('METRICS_REFRESH_THRESHOLD_HOURS', '1'))

# Scoring weights (must sum to 100)
SCORING_WEIGHTS = {
    'aqi': 0.30,
    'crime': 0.25,
    'literacy': 0.20,
    'temperature': 0.15,
    'density': 0.10,
}

# Error monitoring. Off unless SENTRY_DSN is set. Request bodies (which hold chat messages) and personal data
# such as IP addresses are never sent, matching what the privacy policy says about visitors' messages.
SENTRY_DSN = os.environ.get('SENTRY_DSN', '')
if SENTRY_DSN:
    import sentry_sdk

    sentry_sdk.init(
        dsn=SENTRY_DSN,
        environment=os.environ.get('SENTRY_ENVIRONMENT', 'development' if DEBUG else 'production'),
        # Tags each issue with the deployed version; Render sets RENDER_GIT_COMMIT on every deploy.
        release=os.environ.get('SENTRY_RELEASE') or os.environ.get('RENDER_GIT_COMMIT') or None,
        traces_sample_rate=float(os.environ.get('SENTRY_TRACES_SAMPLE_RATE', '0')),
        send_default_pii=False,
        max_request_body_size='never',
        # Local variables in a stack trace can hold a visitor's chat message.
        include_local_variables=False,
    )
