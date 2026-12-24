import os
from pathlib import Path
import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

DEBUG = os.getenv('DJANGO_DEBUG', 'False') == 'True'
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY') or ('dev-only-insecure-key' if DEBUG else '')
if not SECRET_KEY:
    raise ImproperlyConfigured('Set DJANGO_SECRET_KEY, or DJANGO_DEBUG=True for local work (see .env.example).')
ALLOWED_HOSTS = os.getenv('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Lets forms (including the admin login) submit over https on the live domain.
CSRF_TRUSTED_ORIGINS = ['https://' + ('*' + h.strip() if h.strip().startswith('.') else h.strip())
                        for h in ALLOWED_HOSTS if h.strip() not in ('', '*', 'localhost', '127.0.0.1')]

# Simulated M-Pesa lets anyone "pay" for free, so it is off outside DEBUG unless switched on.
MPESA_SIMULATE = os.getenv('MPESA_SIMULATE', str(DEBUG)) == 'True'
INSTALLED_APPS = [f'django.contrib.{a}' for a in ('admin', 'auth', 'contenttypes', 'sessions', 'messages', 'staticfiles')] + [
    f'apps.{a}' for a in ('core', 'accounts', 'services', 'bookings', 'quotations', 'operations', 'billing', 'inventory', 'notifications')]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # serves CSS and JS when DEBUG is off
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'], 'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
        'apps.core.context_processors.business',
        'apps.notifications.context_processors.notifications']},
}]
DATABASES = {'default': dj_database_url.config(default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}
AUTH_USER_MODEL = 'accounts.User'
AUTHENTICATION_BACKENDS = ['apps.accounts.security.ThrottledBackend']
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'bookings:mine'
LOGOUT_REDIRECT_URL = 'core:home'
AUTH_PASSWORD_VALIDATORS = [{'NAME': f'django.contrib.auth.password_validation.{n}'} for n in (
    'UserAttributeSimilarityValidator', 'MinimumLengthValidator', 'CommonPasswordValidator', 'NumericPasswordValidator')]
LANGUAGE_CODE = 'en-gb'
TIME_ZONE = 'Africa/Nairobi'
USE_I18N = USE_TZ = True
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
WHITENOISE_USE_FINDERS = True  # works even if the host does not run collectstatic
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
STORAGES = {
    'default': {'BACKEND': os.getenv('MEDIA_STORAGE_BACKEND', 'django.core.files.storage.FileSystemStorage')},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}
# Uploads go to a private Supabase Storage bucket when its endpoint is set; local disk otherwise.
# Public pages get short-lived signed links; job photos are still served only through the app.
if os.getenv('SUPABASE_S3_ENDPOINT'):
    s3 = {option: os.getenv(name) for option, name in (
        ('endpoint_url', 'SUPABASE_S3_ENDPOINT'), ('region_name', 'SUPABASE_S3_REGION'),
        ('access_key', 'SUPABASE_S3_ACCESS_KEY_ID'), ('secret_key', 'SUPABASE_S3_SECRET_ACCESS_KEY'),
        ('bucket_name', 'SUPABASE_S3_BUCKET'))}
    if not all(s3.values()):
        raise ImproperlyConfigured('Set all five SUPABASE_S3_ variables (see .env.example).')
    STORAGES['default'] = {'BACKEND': 'storages.backends.s3.S3Storage', 'OPTIONS': {
        **s3, 'addressing_style': 'path', 'signature_version': 's3v4', 'default_acl': None,
        'querystring_auth': True, 'file_overwrite': False}}
if not DEBUG:
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
    # The host's proxy (e.g. Railway) handles HTTPS and says so in this header.
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = os.getenv('DJANGO_SSL_REDIRECT', 'True') == 'True'
    SECURE_HSTS_SECONDS = int(os.getenv('DJANGO_HSTS_SECONDS', '3600'))

# Email, used for password reset. Without a mail server, DEBUG prints emails in the terminal.
EMAIL_HOST = os.getenv('EMAIL_HOST', '')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = True
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'no-reply@localhost')
EMAIL_BACKEND = 'django.core.mail.backends.%s.EmailBackend' % ('smtp' if EMAIL_HOST else 'console')
PASSWORD_RESET_ENABLED = bool(EMAIL_HOST) or DEBUG  # no dead "forgot password" link