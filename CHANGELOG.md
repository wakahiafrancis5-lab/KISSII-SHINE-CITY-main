# Changelog

## 7a (untested)
- Postgres driver and optional private Supabase Storage for uploads, set by environment variables.

## Stage 6d part 2
- Speed check; fixed repeated photo queries on the cleaner jobs page.
- A quotation cannot be accepted at a price the customer has not seen.
- The bookings-per-slot limit now locks, ready for Postgres.
- Added quote-to-receipt journey test.

## Stage 6d part 1
- Phone finish: full-width buttons, styled dropdowns, menu spacing, unread dot, named panels for missing photos.

## Stage 5D
- Live two-way messages between customer and company on each quotation.

## Stage 6c
- Phone and desktop polish: staff tables, staff menu, spacing, pop-up position.

## Stage 5C part 3
- Live two-way messages between customer and company on each booking.
## Stage 1
Django foundation, custom User, service and settings models, design system, homepage, tests, documentation.
## Stage 2
Public pages, FAQ, testimonial, gallery and contact models, editable hero and about text.

## Stage 3
- Accounts, dynamic pricing, bookings, quotations and booking lifecycle.
- Added setup.bat, start.bat and HANDOVER.md.

## Stage 4
- Staff dashboard, scheduling, cleaner interface, per square metre pricing, sofa image.

## Stage 5A
- Invoices, PDF invoices and receipts, simulated M-Pesa payments, cash recording. New dependency: reportlab.

## Stage 5B
- Expenses, inventory with stock history, manager reports.

## Stage 5C (part 1)
- Real-time notifications and live page updates, including team assignment and schedule changes.
- Added usage limit working rules to CLAUDE.md.

## Stage 5C (part 2)
- Private before/after job photos. Customer reviews with manager approval.

## Stage 6a
- Login locks for 15 minutes after 5 wrong tries.

## Stage 6b
- Password reset by email. HTTPS redirect and HSTS outside DEBUG.
