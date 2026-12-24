# Deployment
## Local
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # Windows: copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
## Production
Stage 7 (Supabase and Railway). Not deployed; a production server and static file handling are not configured yet.
