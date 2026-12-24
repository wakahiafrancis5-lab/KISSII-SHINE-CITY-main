# Schema (Stage 1)
- accounts.User: AbstractUser + role (customer default, cleaner, manager), phone. Role does not grant Django admin access; is_staff does.
- services.Service: name (unique), slug (unique), summary, options_note, image, is_active, order. Ordered by order, name. Seeded by 0002_seed.
- core.SiteSettings: business_name, phone, email, address, opening_hours. Always pk=1.
No relationships yet.
## Stage 2
- Service: + description, price_from (nullable decimal, >= 0 in forms, KSh).
- SiteSettings: + hero_title, hero_text, about.
- core.FAQ: question, answer, order, is_published.
- core.Testimonial: name, quote, is_published (default False), created.
- core.GalleryItem: caption, service (FK, SET_NULL), before, after, is_approved (default False), created.
- core.ContactMessage: name, phone, email, message, handled, created.

## Stage 3
- ServiceOption(service, name, price nullable, is_active, order)
- Booking(customer, service, option_name, quantity, total, date, slot, address, notes, status)
- Quotation(customer, service, details, amount, status, booking)

## Stage 4
- ServiceOption.per_sqm; Booking.area, Booking.cleaners; SiteSettings.jobs_per_slot

`quotations.QuotationMessage`: quotation, sender, text, created.
