# Environment variables (read in config/settings.py)
| Name | Purpose |
|---|---|
| DJANGO_DEBUG | True for local work; defaults to False |
| DJANGO_SECRET_KEY | required when DEBUG is off |
| DJANGO_ALLOWED_HOSTS | comma-separated hosts |
| DATABASE_URL | optional; SQLite if unset |
| MEDIA_STORAGE_BACKEND | storage class for uploads |
| SUPABASE_S3_ENDPOINT, _REGION, _ACCESS_KEY_ID, _SECRET_ACCESS_KEY, _BUCKET | private Supabase Storage bucket for uploads; all or none |
