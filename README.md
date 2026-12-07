# StudentHub FC Pune — revised source

This is a security and deployment remediation candidate, not a certified production release. Original demo database and stale compiled frontend are intentionally excluded. Keep the original archive as a backup.

## Local setup (Python 3.11, Node 22)
From the project root:

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r backend/requirements.txt
cd frontend
npm install
npm run build
cd ..
python -m backend.bootstrap
python run.py
```
Open http://127.0.0.1:8000. Create spaces and managers using the administrator account. For isolated demonstration data only, set DEMO_SEED=true before starting a fresh development database; never use this database in production.

## Docker candidate
Copy `.env.example` to `.env` and populate POSTGRES_PASSWORD, JWT_SECRET (generate with `python -c "import secrets; print(secrets.token_urlsafe(48))"`) and DATABASE_URL (`postgresql://studenthub:URL_ENCODED_PASSWORD@db:5432/studenthub`). Run `docker compose up --build -d`, then `docker compose exec backend python -m backend.bootstrap`. The app binds to host loopback port 8000; configure an HTTPS reverse proxy before exposing it. Database and uploads use named volumes. Back up both before upgrades. Never run `docker compose down -v` on live data.

## Tests
`python -m pytest backend/tests -q` uses a temporary SQLite database. CI configuration is included but has not run here. See CHANGELOG.md for limitations.

## Release candidate 2
Use `npm ci` for reproducible frontend installation. The browser authenticates via HttpOnly cookie and CSRF header; script clients may use bearer JWT. Logout invalidates all existing sessions for that account. Newly created managers must change their temporary password before accessing protected functions. Administrators may reset a manager password using POST /api/admin/managers/{id}/reset-password. The public request form is now backed by the database and the admin dashboard has a review page. Notice deletion now hides the record, which can be restored by setting is_hidden=false.
Run `alembic upgrade head` before production startup (Docker image does it automatically). Avoid concurrent migration processes. Run `bash scripts/backup.sh` for a local PostgreSQL and attachment backup when Docker is running. Configure off-site storage, retention and a restore drill before production. Use the example Caddyfile with a real domain and DNS, and configure an edge request-body limit/rate limiter. For orphan cleanup, run `python -m scripts.cleanup_uploads` first; apply only during a maintenance window after a backup.

## RC5 campus services (7 December 2026)

Eight structured modules are available under **Campus services**: lost/found, housing, events, jobs, study materials, academic updates, marketplace and communities. Four explicitly fictional demonstration records per category (32 total) are seeded in local demo mode. Illustrations are original diagrams and sample PDFs, not real listings. Notifications are intentionally excluded.

### Windows quick start (PowerShell, extracted project folder)
```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
$env:DEMO_SEED = "true"
.venv\Scripts\python.exe run.py
```
Open http://127.0.0.1:8000. Built frontend is included. Demo-only credentials: student `demo_student / DemoStudent123!`, manager `cse_manager / manager123`, admin `admin / admin123`. Never expose these credentials or a demo-mode database publicly.

### Production
Run migrations using Alembic (revision 003). Preserve the PostgreSQL database and uploads volume; back them up before upgrading. Use HTTPS, strong JWT secret and production mode. Create a unique first administrator using `python -m backend.bootstrap` (or Docker: `docker compose exec backend python -m backend.bootstrap`). Default production configuration does not seed demo accounts. Administrators create real spaces, assign managers and verify student registrations manually. For a dedicated teacher-demo deployment after administrator setup, explicitly run `python -m backend.campus_seed --demo-listings-only` (or Docker equivalent) for 32 labelled fictional listings with no production demo passwords. Do not run that command on a live college service unless the college approves sample content. Use `DEMO_SEED=false` in production.

### Verification and limitations
- Student registration is kept inactive until an administrator manually verifies identity/email and activates it. Password recovery is administrator-assisted with a temporary password; automated email links and SMTP are not configured.
- Listings with photos support up to six files, 10 MB each. Images are decoded, re-encoded and stripped of metadata. PDF files are signature checked; server-side malware scanning is not provided. PDF previews open in the browser's PDF viewer.
- Map links open Google Maps; distance is a manually entered approximation, not routing-service calculation.
- Campus listing filters include status, category fields, price, dates, and pagination. Event times are interpreted as India local time. Claim requests are private; managers must verify proof offline before approving.
- Official notices stay in the original notice-board system. Guest notice bookmarks stay local; signed-in bookmarks are stored in the database.
- No notification or email delivery system is included. Cloud deployment, real PostgreSQL/Docker runtime validation, and backup restore drill require the target environment.
