# Routes
- `/` core:home (apps.core.views.home): homepage; anchors #services #results #process #faq
- `/admin/` Django admin
- `/media/` local uploads, served only when DEBUG

No forms or APIs yet.
## Stage 2
/services/, /services/<slug>/, /pricing/, /about/, /gallery/, /testimonials/, /faq/, /contact/ (GET and POST, core.forms.ContactForm with honeypot). Views in apps/core/views.py.

## Stage 3 routes
/account/register/, /account/login/, /account/logout/ (POST), /account/, /book/<slug>/, /quote/<slug>/, /account/bookings/<id>/cancel/ (POST), /account/quotes/<id>/accept/, /account/quotes/<id>/decline/ (POST)

## Stage 4 routes
/staff/ (bookings, schedule, quotes, messages, team), /staff/jobs/ for cleaners. Managers: role=manager or superuser.

`/quotes/<id>/messages/`: quotation message thread (the customer and managers only).
