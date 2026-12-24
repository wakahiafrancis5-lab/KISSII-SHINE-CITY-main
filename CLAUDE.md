# Instructions for any developer or Claude account
1. Read HANDOVER.md and PROJECT_PROGRESS.md, check `git log`, then open only the files the task needs.
2. Django server-rendered only. No React/Vue/Angular/Svelte or separate frontend. SQLite until Stage 7; Supabase and Railway only then.
3. One stage at a time; wait for the owner's instruction. Never force-push or rewrite history. Never commit secrets (the repo is PUBLIC).
4. Never hardcode prices. Validate money, roles, prices and statuses server-side. No fake statistics, reviews or working-looking dead buttons.
5. Uploads go through Django storage; bundled assets live in static/.
6. Finish a stage with: check, tests, docs, commit, push (only claim it if done), ZIP cleaning_platform_stage_N.zip.
7. Owner's goal: win a build competition, so visual quality and working features both matter.

## Protect the Claude usage limit (several people build this, each with Claude)
**Owner's standing instruction, for every Claude account that clones this project: we work a little at a
time. Finish one small stage completely before the usage limit runs out. Never build everything at once.**
- End every session by telling the owner: what was finished, what is left, and the next small part.
- Do ONE small stage or part per session, only the one the owner asks for. Never build everything at once.
- Before starting, say what the part covers. If it looks too big to finish, split it and do the first half.
- Read only what the part needs: these notes, `git log`, then the relevant files. Do not read the whole repo.
- A part must end complete: working, tested, notes updated, committed and pushed. If the limit is near,
  stop adding features and finish that. Never leave half-built work unrecorded.
- The owner's rule: if the usage limit runs out, it should run out AFTER a part is complete, never in the middle.
  So size each part small, do the working feature and its tests first, and leave extras for later.
- Do not paste or re-read whole files or long outputs when a search or a few lines will do.
- After finishing, report what is left and stop. Do not start the next part without being asked.

## Stage plan
1 Foundation and design system. 2 Public website (catalogue, service pages, pricing, about, contact, gallery, testimonials, FAQs).
3 Accounts, dynamic pricing, bookings, quotations, lifecycle. 4 Admin dashboard, management modules, scheduling, staff interface.
5 Payments/M-Pesa test mode, invoices/receipts PDF, expenses, inventory, job photos, reviews, notifications, reports.
6 Testing, security, performance, responsive polish. 7 Supabase Postgres and Storage, Railway.
The owner holds the full original brief; ask for it if a requirement is unclear.
