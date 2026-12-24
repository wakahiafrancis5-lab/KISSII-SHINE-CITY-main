# Kissii Shine City
Cleaning services website and management platform (Django templates).

**Windows:** double-click `setup.bat` once, then `start.bat` each time. Continuing the build: see HANDOVER.md.

**Manual setup:**

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # Windows: copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Site: http://127.0.0.1:8000, admin: /admin/. Start with CLAUDE.md and PROJECT_PROGRESS.md.
