# Progress
**Current:** Stages 1 to 6 done (6d: speed check and booking, quotation and payment tests, 45 tests pass).
Run `python manage.py migrate` after pulling.

## What is left (one part per session)
7a code is written but NOT run or tested (packages could not be installed). Verify on Supabase first.
1. **7a** Supabase Postgres and storage for uploaded files (photos must move to persistent storage).
   Note: job photos are private (served through the app), so their bucket must not be public.
2. 7b: deploy on Railway, production settings, final check on the live site. Set MPESA_SIMULATE=True
   if judges should try test payments (it is off outside DEBUG).
Owner's part: enter option prices and business contact details in admin, upload mattress and upholstery photos,
approve FAQ text, provide Supabase and Railway accounts.

## Alerts: what works and what does not
Live alerts and self-refreshing pages (static/js/live.js, every 5 seconds) cover bookings, status, cleaners,
schedule changes, quotations, payments, photos, reviews, contact messages and both message threads. They work
only while the site is open: no email, SMS or phone push. A customer is not told when a review is published.

## Earlier notes
6c: Mattress and upholstery show a named colour panel until photos are uploaded.
Real reset emails need EMAIL_HOST etc. (.env.example). Reset requests are not rate limited.

5B added: staff Expenses, Inventory (stock changes are logged, never negative) and Reports (date range). Stock purchases are not auto-recorded as expenses.

5A added: apps/billing (invoice raised when a confirmed booking's invoice is first opened, simulated M-Pesa, manager records cash, invoice and receipt PDFs). MPESA_SIMULATE defaults to DJANGO_DEBUG. Not built: real Daraja sandbox (needs keys), refunds, partial payments.

Stage 4 added: /staff/ dashboard, bookings, weekly schedule, cleaner assignment, quotations, messages, team; cleaner "My jobs"; bookings-per-slot limit; per square metre pricing; sofa card image.

Stage 3 added: register/login/logout, ServiceOption pricing (edit on each Service in admin), bookings with lifecycle, quotations (price in admin, set status Priced, customer accepts or declines).

Open: no option prices entered yet (services fall back to quotation); no email notifications; no browser visual check.

Stage 2 added: services, service detail, pricing, about, contact (saves messages), gallery, testimonials, FAQ pages; admin-managed content. Booking and quotation pages are Stage 3. No email on contact messages yet (check admin). Process steps and car/results copy are still in the template.

## Done
Django project, 8 apps, custom User with roles, Service and SiteSettings models with admin, seeded services, base templates, design system, responsive homepage with before/after slider, tests.

## Local testing
Owner has run the site locally. Mattress and upholstery still need photos (upload in admin > Services). Option prices must be entered in admin.

## Known issues
- A manager can cancel a paid booking; refunds are not built, so the payment stays in reports.
- Supplied photos are low resolution in places (carpet halves 447px wide); ownership/licence unconfirmed; captioned as illustrative.
- Business phone, email, address, hours unset (add in admin). FAQ copy needs owner approval.
- Google Fonts loads remotely (system font fallback).

## Handover
Do not recreate the project, User model or seed migration. Service.price_from is display only; Stage 3 adds categories, options and pricing rules and must compute prices server-side. Start at templates/base.html, static/css/main.css, apps/core, apps/services.
