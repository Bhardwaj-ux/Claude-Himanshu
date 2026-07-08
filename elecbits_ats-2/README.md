# Elecbits ATS

A Python (Django) Applicant Tracking System dashboard — job titles, candidates,
resume uploads, and a hiring overview dashboard. Built to deploy on Vercel with
Postgres, or run locally with SQLite.

## Demo login

```
Email:    admin@xyz.com
Password: 12345
```

This account is created automatically by `python manage.py seed_demo`, which
also runs on every Vercel deploy (see `build_files.sh`) since Vercel's
serverless functions have no interactive shell to run `createsuperuser` after
the fact.

**Change this password before storing real candidate data.** It's a demo
credential, not a secure one — see Security notes below.

## Features (Phase 1)

- Email/password login
- Dashboard: total jobs, total candidates, total resumes uploaded, recent activity
- Job titles: create/edit, with employment type and open/closed/on-hold status
- Candidates: add, edit, search (by name/email/job/skill), filter by status
- Individual candidate page: details, skills, status updates, resume history
- Resume upload (PDF/DOC/DOCX, 5 MB limit), tied to a candidate
- Settings: display name and light/dark/system theme
- Django admin at `/admin/` for full data access

## Project layout

```
config/            settings, urls, wsgi.py, asgi.py
apps/
  core/             shared abstract base model (created_at/updated_at)
  accounts/         custom User (email login), Role, login/settings views
  jobs/             Job model + views
  applications/     Candidate + Skill models + views (this is "Candidates" in the UI)
  resumes/          Resume model + upload view
  dashboard/         overview page
templates/          one folder per app, extending templates/base.html
```

## Local development

```bash
cp .env.example .env.local     # then edit values if needed (SQLite works out of the box)
bash bootstrap.sh              # creates venv, installs deps, migrates, seeds demo data
source .venv/bin/activate
python manage.py runserver
```

Visit http://127.0.0.1:8000 and log in with the demo credentials above.

## Deploying to Vercel

1. Push this repo to GitHub.
2. Import it into Vercel as a new project. Vercel auto-detects Django via
   `manage.py` and `requirements.txt`.
3. **Critical: check "Root Directory" in your Vercel project settings.**
   It must point at the folder that directly contains `manage.py` — if you
   unzipped/committed this project into a subfolder of a larger repo (e.g.
   `my-repo/elecbits_ats/manage.py`), set Root Directory to `elecbits_ats`.
   If `manage.py` is at your repo's top level, leave it blank/default. This
   is the single most common cause of a `NOT_FOUND` error on first deploy —
   see the troubleshooting section below.
4. Set these Environment Variables in the Vercel project settings:

   | Variable | Required | Notes |
   |---|---|---|
   | `SECRET_KEY` | Strongly recommended | Generate with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`. If unset, the app still deploys with a temporary key (see Security notes) rather than failing the build. |
   | `DATABASE_URL` | Yes, for real use | Postgres connection string — SQLite is read-only on Vercel. If unset, the app still deploys but logins/writes will error until you add it. |
   | `DEBUG` | No | Leave unset or `false` in production |
   | `APP_URL` | Recommended | Your production URL, used for CSRF |

5. Deploy. `build_files.sh` runs migrations and seeds the demo admin login
   automatically as part of the build.
6. Visit `https://<your-deployment>.vercel.app/healthz/` first. It returns
   JSON with no database/auth dependency, so it tells you immediately
   whether the deployment itself is reachable before you debug anything else.

### Why this uses WSGI, not ASGI

`settings.py` only sets `WSGI_APPLICATION`, not `ASGI_APPLICATION`, and
`vercel.json` points its `functions` key at `config/wsgi.py`. Vercel's rule is:
if *both* WSGI and ASGI are configured, it uses ASGI — which means the entry
file (`config/asgi.py`) and `vercel.json` have to agree exactly, or the build
succeeds but nothing gets routed. Since nothing here needs async/WebSockets,
we removed that failure mode entirely by sticking to WSGI-only.
`config/asgi.py` is still in the repo, unused, in case you add Channels later.

Static files: `STATIC_ROOT` is configured, so Vercel runs `collectstatic`
automatically and serves the results from its CDN — no extra config needed.

## Troubleshooting a `NOT_FOUND` (404) error on Vercel

This is a **platform-level** 404 — it means Vercel never routed your request
to Django at all (different from a normal Django "page not found"). In order
of likelihood:

1. **`manage.py` isn't where Vercel is looking.** Check Root Directory in
   Project Settings (see step 3 above). Confirm on GitHub.com that `manage.py`
   is directly visible at the path Root Directory points to — not nested one
   level deeper than you think.
2. **The build failed and no deployment ever succeeded**, so the domain has
   nothing bound to it. Check the **Deployments** tab — if the latest one
   says "Error," open it and read the build log. (This version of the project
   no longer hard-fails on missing `SECRET_KEY`/`DATABASE_URL`, which used to
   be a common cause of exactly this — see Security notes.)
3. **Hit `/healthz/` directly.** If that also 404s, the problem is upstream
   of Django (root directory/detection/build) — focus there, not on app code.
   If `/healthz/` works but other pages don't, Django is running fine and the
   issue is inside a specific view/template — share that page's actual error
   text and I can fix it directly.
4. Wrong URL/domain, or a deleted preview deployment — double check you're
   hitting the current production URL from the Deployments tab.

## Security notes

- Rotate the demo admin password (or delete that account and create your own
  via Django admin) before this holds real candidate data.
- **Set a real `SECRET_KEY` and `DATABASE_URL` on Vercel as soon as you can.**
  If they're missing, the app deliberately still deploys (rather than failing
  the build) but prints a loud warning and runs in a degraded mode: a
  temporary secret key (sessions reset on every redeploy/cold start) and/or
  read-only SQLite (logins and writes will error). This trade-off exists so a
  missing env var gives you a debuggable running app instead of an opaque
  `NOT_FOUND` with no logs — but it's not meant to stay that way. Check
  `/healthz/` any time to see which of these is currently in effect.
- `db.sqlite3` and `.env*` are gitignored — never commit them. Production
  should run on the `DATABASE_URL` Postgres database, not SQLite.
- Resume uploads are restricted to `.pdf/.doc/.docx` and 5 MB by default
  (`MAX_RESUME_UPLOAD_MB` in `settings.py`).

## Known gaps (roadmap)

- No password-reset flow yet (admin can reset via Django admin in the meantime).
- No pagination on the candidates list — fine for a prototype, worth adding
  once candidate volume grows.
- No automated tests yet.
