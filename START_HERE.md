# StudentHub RC4 — Windows local demonstration

This archive contains the working React production build as well as the Python source. No need to install Node just to run it. Use Python 3.11 or 3.12. Extract into a fresh folder and open PowerShell in the folder containing run.py.

1. python -m venv .venv
2. .venv\Scripts\python.exe -m pip install -r backend/requirements.txt
3. For a local demonstration ONLY, set:
   $env:DEMO_SEED = "true"
4. .venv\Scripts\python.exe run.py
5. Open http://127.0.0.1:8000 in your browser.
6. Demo manager: cse_manager / manager123. Demo admin: admin / admin123. These are deliberately insecure development examples, never production credentials. Do not expose this server to the internet.
7. Stop via Ctrl+C. In a new terminal, run:
   .venv\Scripts\python.exe -m pytest backend/tests -q

For a clean non-demo database, use a fresh project folder and leave DEMO_SEED unset. Run .venv\Scripts\python.exe -m backend.bootstrap before run.py, and initialize spaces through the admin console. Do not use the local demo database in production.

## Manual acceptance checklist
- Home: latest notices, priority notices, deadlines and board directory.
- Search for exam notices; open a result.
- Save a notice with its bookmark button, visit Saved notices, remove it.
- Check navigation on narrow mobile dimensions.
- Sign in as manager; create and edit a notice in assigned space.
- Submit a space request; approve it as admin.
- Sign out and verify protected dashboard redirects.
- Report errors with screenshot and terminal output, without passwords.

## Verification
11 backend tests passed. React build succeeded. HTTP smoke checks passed for /, /saved, /search, /api/spaces, /api/notices/search and /health. Browser automation was attempted but Chromium executable is missing in the environment; interactive visual and mobile checks remain unverified. Existing secondary pages retain their layouts with updated shared palette; no live cloud deployment, PostgreSQL or Docker verification. See CHANGELOG.md for outstanding infrastructure and feature work.
