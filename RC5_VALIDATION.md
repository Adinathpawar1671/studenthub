# StudentHub RC5 validation — 7 December 2026

## Observed results
- Backend regression and campus tests: 17 passed.
- Frontend Vite build: successful.
- Chromium browser smoke: all eight module routes opened, each contained four demo records, and detail navigation succeeded. Student sign-in, image upload and submission succeeded. Housing at 375px viewport had no page-level horizontal overflow. No uncaught JavaScript errors observed during that smoke run.
- Auth tests cover CSRF, logout revocation, student activation and reset, manager cross-space authorization, student role restrictions, draft file privacy, file validation, moderation, claim approval, and account bookmarks.
- Production PostgreSQL and Docker were not executed (runtime unavailable). This is a release candidate rather than independently certified production-ready software.

## Release scope / exclusions
Notifications intentionally omitted. Identity and password recovery are administrator-assisted, not automated email. No SMTP, live map distance service, file antivirus scanner, or actual real-world listing verification is integrated. PDF preview uses browser viewer; sample documents and thumbnails are fictional illustrations. All real-world claims must be checked by a manager.

## Production checklist
1. Create fresh PostgreSQL database and persistent upload storage; set unique secrets.
2. Run Alembic migrations; create administrator interactively.
3. Set up HTTPS and reverse proxy; test login and storage over HTTPS.
4. Create verified spaces and assign managers, or explicitly seed fictional listings for a teacher demonstration only.
5. Run production smoke, backup and restore drill before admitting actual students.
