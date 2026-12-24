# Handover: continuing this project on any Claude account

## Message to paste into a new chat
> Continue the project at https://github.com/wakahiafrancis5-lab/KISSII-SHINE-CITY.git
> Read CLAUDE.md, HANDOVER.md and PROJECT_PROGRESS.md first. Do not read the whole repository; open only
> the files the current task needs. Do the next part only, following the usage limit rules in CLAUDE.md, then stop.
> We work a little at a time to save usage: one small part, finished, tested, documented and pushed,
> then stop and tell me what is left. Do not build everything at once.
> My GitHub token: (paste your own)
> What I found while testing: (list problems, or "nothing")

## Access for a second person
- The owner adds them under repo Settings > Collaborators.
- A collaborator needs a classic token with the `public_repo` scope (GitHub fine-grained tokens do not
  cover another person's personal repository). Give it a short expiry and delete it after the session.
- Never put a token in any file here: the repository is PUBLIC.
- The owner should also share the original project brief, which is not stored here.

## What we are building
Website and management platform for Kissii Shine City, a cleaning business (car, sofa, mattress, carpet,
upholstery), for a build competition: it must look good and actually work.

## How we build it
Rules and the stage plan are in CLAUDE.md. Django server-rendered templates, plain CSS and JS, SQLite
until Stage 7. One stage at a time, when the owner asks.

## Where we are
See PROJECT_PROGRESS.md (kept current). Ask for test feedback before starting the next part.

## Map
| Area | Where |
|---|---|
| Public pages | apps/core, templates/core |
| Login and registration | apps/accounts |
| Services and prices | apps/services |
| Bookings and customer account | apps/bookings |
| Quotations | apps/quotations |
| Staff dashboard and cleaner jobs | apps/operations, templates/operations |
| Invoices and payments | apps/billing, templates/billing |
| Inventory | apps/inventory |
| Expenses and reports | apps/billing |
| Look and feel | templates/base.html, static/css/main.css, static/js/main.js |

## Run and check
- Windows: `setup.bat` once, then `start.bat`.
- Other systems: see README.md.
- Tests: `python manage.py test` (needs `.env`, or DJANGO_DEBUG=True).

## Before ending a session
Run tests, update PROJECT_PROGRESS.md (current stage, exact next step, open issues) and CHANGELOG.md,
commit and push. If limits are close, push what works and note what is unfinished.
