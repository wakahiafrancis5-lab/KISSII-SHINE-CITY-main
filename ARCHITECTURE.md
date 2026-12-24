# Architecture
Django 5.2 monolith, server-rendered templates, plain CSS and a little JavaScript.

| App | Responsibility |
|---|---|
| core | public pages, site settings, content |
| accounts | User, roles, authentication, customer portal |
| services | catalogue, options, pricing rules |
| bookings | bookings, slots, status history |
| quotations | requests, photos, quotes |
| operations | staff, assignments, scheduling, job photos, staff UI |
| billing | payments, invoices, receipts, expenses, M-Pesa |
| inventory | materials, suppliers, stock movements |

Reviews and gallery go in core, notifications and reports become their own apps in Stage 5.
Database approach: one `DATABASE_URL`; Decimal for money; price snapshots on bookings; history rows for status changes; constraints in the database.
Business logic belongs in per-app `services.py`/model methods, not views.

## GitHub workflow
`main` holds verified stages. Each later stage uses a `stage-N-name` branch, merged after checks and tests.
