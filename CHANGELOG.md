# StudentHub remediation, release candidate 2

## Implemented
All source-level hardening from release 1 retained: environment secrets, production demo guard, administrator bootstrap, CORS, upload signature validation and size limit, notice-linked attachment downloads, path traversal guard, Docker build and private database networking, persistent volume, health check, public directory query optimization, temporary test database and CI.
New: browser HttpOnly JWT cookies with SameSite=Strict and CSRF header, logout and password-change revocation via session version, mandatory first-login rotation for new managers, admin reset endpoint, removed demo login display, public space-request submission and admin review UI, transactional approval, explicit Alembic initial migration, archive/restore via visibility flag, audit records for admin/manager mutations and successful logins, additional API regression tests, npm lockfile, public search pagination controls, backup script and HTTPS proxy template, dry-run orphan attachment cleanup.
## Limitations and remaining gates
Not a production-certified release. Docker and a live PostgreSQL server are unavailable here. The migration is a baseline using current ORM metadata; future migrations should be immutable explicit operations. Login throttling is process-local; configure edge/shared throttling before scaling. No malware scanner, per-user upload quota, cloud object storage, email/web notifications, PostgreSQL full-text search, independent draft/archived lifecycle, complete admin/manager pagination, comprehensive audit events, advanced analytics, frontend end-to-end browser tests, dependency vulnerability review, live monitoring, automated deployment/rollback or scheduled off-site backup/restore drill. Reset endpoint requires an authorized administrator to convey temporary credentials; no self-service email reset. Search pagination is basic; needs filter/page edge-case tests. Deployment requires a real domain, TLS termination, managed secrets, PostgreSQL, and operational verification. A single-server deployment with persistent volume remains the intended baseline.

## RC3 UI update
New editorial homepage, original architectural line illustration (not a photo of the college), responsive navigation, shared navy/maroon academic palette, notice rows with bookmarks, saved notices route, date/deadline section, local favicon and locally available typography. Secondary pages retain original functionality and layouts with coordinated styling. React production bundle rebuilt. Eleven backend tests passed and six HTTP smoke routes returned 200. Interactive browser test blocked by missing Chromium binary.

## RC4 — consistent campus portal UI
All 19 page components reviewed for typography and styling. Replaced serif/editorial typography and oversized hero with Segoe UI/Arial, compact headings, factual homepage overview, subdued slate-blue palette, standardized controls, list-first notices and responsive staff navigation. Manager and admin dashboards use shared role-specific navigation; public directory, search, notice detail, requests, saved notices, login, password change and all staff management forms inherit the same design system. Existing backend functionality unchanged. Production frontend build verified; real browser visual verification remains outstanding.

## RC5
- Structured campus service listings, category-specific forms, images and PDF links.
- Student account registration, administrator verification and password reset, account-scoped saved notices, moderation and private claims/contact/report requests.
- Demo-only seed with 32 labelled sample listings and sample attachments.
- Alembic revisions 002 and 003; cleanup script protects new campus attachments.
- Notifications excluded.
