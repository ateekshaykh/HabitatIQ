import os
from pathlib import Path
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env in project root (only if exists and not on Render)
# On Render, environment variables are set directly, so we skip .env loading
env_path = BASE_DIR.parent / '.env'
if env_path.exists() and not os.environ.get('RENDER'):  # Skip on Render (detected by RENDER env var)
    load_dotenv(env_path)

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'insecure-default-key-for-dev')

DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'

allowed_hosts_env = os.environ.get('DJANGO_ALLOWED_HOSTS', '*')
ALLOWED_HOSTS = [host.strip() for host in allowed_hosts_env.split(',')]
# Always allow Vercel domains and Render
ALLOWED_HOSTS.extend(['.vercel.app', '.onrender.com', 'localhost'])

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

CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

# URL settings
APPEND_SLASH = False

# Disable debug in production unless explicitly set
if not os.environ.get('DJANGO_DEBUG'):
    DEBUG = False

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [],
    'DEFAULT_PERMISSION_CLASSES': ['core.auth.HasAccessToken'],
    'DEFAULT_THROTTLE_RATES': {
        'access_code': os.environ.get('ACCESS_CODE_THROTTLE', '10/min'),
    },
}

OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
AI_PROVIDER = os.environ.get('AI_PROVIDER', 'rule_based')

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
EXTERNAL_API_TIMEOUT = int(os.environ.get('EXTERNAL_API_TIMEOUT', '10'))
METRICS_REFRESH_THRESHOLD_HOURS = int(os.environ.get('METRICS_REFRESH_THRESHOLD_HOURS', '1'))

# Demographic data refresh threshold (in hours) - Census/NCRB data changes infrequently
DEMOGRAPHICS_REFRESH_THRESHOLD_HOURS = int(os.environ.get('DEMOGRAPHICS_REFRESH_THRESHOLD_HOURS', '24'))

# Scoring weights (must sum to 100)
SCORING_WEIGHTS = {
    'aqi': 0.30,
    'crime': 0.25,
    'literacy': 0.20,
    'temperature': 0.15,
    'density': 0.10,
}
