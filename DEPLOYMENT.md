# HabitatIQ Deployment Guide

This guide covers deploying HabitatIQ with:
- **Supabase** (PostgreSQL Database)
- **Vercel** (Frontend)
- **Render** (Backend)

---

## Prerequisites
- GitHub account
- Vercel account (sign up with GitHub)
- Render account (sign up with GitHub)
- Supabase account (sign up with GitHub)

---

## Step 1: Push to GitHub

Initialize git and push:
```bash
cd habitatiq
git init
git add .
git commit -m "Initial commit - HabitatIQ"
# Create a new repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/HabitatIQ.git
git push -u origin master
```

---

## Step 2: Supabase (Database)

1. Go to [supabase.com](https://supabase.com) → New Project
2. Name: `habitatiq`
3. Database Password: Save this for later
4. Wait for setup (1-2 minutes)

5. Get the connection details:
   - Click the **Connect** button in the top bar of the project
   - Choose **Session pooler** (the direct host is IPv6-only on the free plan, which Render may not reach)
   - Choose the **Parameters** view to see each value separately

6. Note these values:
   - HOST: the pooler host, like `aws-0-<region>.pooler.supabase.com`
   - PORT: `5432`
   - USER: `postgres.<project-ref>` (with the project reference, not just `postgres`)
   - PASSWORD: Your database password (reset it under Database → Settings if you forgot it)

---

## Step 3: Render (Backend)

1. Go to [render.com](https://render.com) → New → Web Service
2. Connect your GitHub repository
3. Settings:
   - Name: `habitatiq-backend`
   - Branch: `master`
   - Root Directory: leave empty (the repository root). `requirements.txt` is there and `manage.py` is in `backend/`.
   - Build Command: `cd backend && pip install -r ../requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate && python manage.py seed_data`
     (`collectstatic` gathers the files WhiteNoise serves; without it the Django admin shows up with no styling or
     icons. `migrate` and `seed_data` run here rather than at start so restarts are fast and a failed migration
     stops the deploy while the previous version keeps running. `seed_data` only adds missing cities and keeps
     everything else, so it is safe to run on every deploy.)
   - Start Command: `cd backend && gunicorn habitatiq.wsgi --timeout 120`
     (No `--workers` flag: gunicorn reads `WEB_CONCURRENCY`, which Render sets from the instance size, so a small
     instance is not run with more workers than its memory allows. Set `WEB_CONCURRENCY` yourself to change it.
     Rate limits are counted per worker, so they are exact with one worker and looser with more.)
   - Python version: the `.python-version` file at the repository root pins Python 3.12, the version CI tests.
     Do not also set a `PYTHON_VERSION` environment variable, which would override the file.

4. Environment Variables (add these):
   ```
   DJANGO_SECRET_KEY = (generate a secure random key)
   DJANGO_DEBUG = False
   DJANGO_ALLOWED_HOSTS = your-backend.onrender.com
   CORS_ALLOWED_ORIGINS = https://your-project.vercel.app
   USE_POSTGRES = true
   POSTGRES_DB = postgres
   POSTGRES_USER = postgres.<project-ref>
   POSTGRES_PASSWORD = (your Supabase password)
   POSTGRES_HOST = aws-0-<region>.pooler.supabase.com
   POSTGRES_PORT = 5432
   AI_PROVIDER = openai (or rule_based)
   OPENAI_API_KEY = your-openai-key (optional)
   OPENAI_MODEL = (a current model name from your OpenAI account; the built-in default is retired)
   ACCESS_CODE = your-shared-access-code (optional, leave out for open access)
   JEV_ENABLED = True (optional; sends chat messages to TypeSafe, see README)
   TYPESAFE_API_KEY = your-typesafe-key (needed with JEV_ENABLED)
   ```
   `USE_POSTGRES` must be exactly `true` (no quotes, no spaces). Without it the app silently uses a SQLite file
   inside the container, which Render erases on every restart and deploy, and the deploy log shows a
   `core.W001` warning saying so. A working database prints `No migrations to apply` on later starts.

   Render puts one proxy in front of the backend, which is the default for `THROTTLE_NUM_PROXIES`. If you add
   another (for example Cloudflare), set `THROTTLE_NUM_PROXIES=2` so rate limits use the real client address.

   **Health check and monitoring.** Set the service's Health Check Path to `/api/health/`. It returns `200` when the
   app can reach its database and `503` when it cannot, needs no access code and is exempt from the HTTPS redirect.
   Point an uptime monitor (for example UptimeRobot) at the same URL to be alerted when production is down. For
   error reports, create a Sentry project and set `SENTRY_DSN`; leave it out to switch Sentry off. Request bodies,
   which hold chat messages, local variables and personal data are not sent. Events are tagged with the deployed commit
   (`RENDER_GIT_COMMIT`), so there is no release variable to set. In Sentry, turn on Prevent Storing of IP Addresses
   (Settings → Security & Privacy) so visitor addresses are not kept.

   **PostgreSQL is required.** In production the backend refuses to start on SQLite, because Render erases the SQLite
   file on every restart and deploy. Set `USE_POSTGRES=true` with the `POSTGRES_*` variables (above). If the deploy
   log shows "Production needs PostgreSQL", one of them is missing or misspelled.

   **Admin address and HTTPS.** Add `ADMIN_URL = manage-<something-random>/` so the Django admin is not at the
   well-known `/admin/`; a deploy check warns while it is left at the default. In production the backend redirects
   HTTP to HTTPS, marks cookies secure and sends HSTS (one year). It trusts Render's `X-Forwarded-Proto` header to
   tell HTTP from HTTPS. If a health check that calls the service over plain HTTP starts failing with a redirect,
   point it at an HTTPS URL. While you first roll out HTTPS, set `DJANGO_HSTS_SECONDS=3600`, because a browser cannot
   return to HTTP for as long as the header says.

   **Deleting old data.** Chat messages and comparisons are saved in the database and are only removed by
   `python manage.py purge_old_data`, which deletes anything older than `DATA_RETENTION_DAYS` (default `90`).
   It has to run on a schedule, or nothing is ever deleted. Two ways:

   - *Free: GitHub Actions.* The `Purge old data` workflow (`.github/workflows/purge-old-data.yml`) runs daily at
     03:17 UTC and connects to the same Postgres database. In the repository go to Settings → Secrets and variables
     → Actions and add these repository secrets, with the same values as on Render: `POSTGRES_HOST`, `POSTGRES_PORT`,
     `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`. To change the 90 days, add a repository *variable*
     `DATA_RETENTION_DAYS`. Then open Actions → Purge old data → Run workflow once with "dry run" ticked to check it
     connects and see what it would delete; scheduled runs delete for real. GitHub switches scheduled workflows off
     after 60 days without repository activity, so re-enable it if you see that notice.
   - *Paid: Render Cron Job* with the same build command and environment variables as the web service, schedule
     `0 3 * * *` and command `cd backend && python manage.py purge_old_data`.

5. Click "Create Web Service"

6. After deploy, note your URL (e.g., `https://habitatiq-backend.onrender.com`)

---

## Step 4: Vercel (Frontend)

1. Go to [vercel.com](https://vercel.com) → New Project
2. Import your GitHub repository
3. Settings:
   - Framework Preset: `Vite` (or `Other`)
   - Build Command: `npm run build`
   - Output Directory: `dist`

4. Environment Variables:
   ```
   VITE_API_BASE_URL = https://habitatiq-backend.onrender.com/api
   VITE_SITE_URL = https://your-project.vercel.app
   ```
   `VITE_SITE_URL` is your frontend's public address. It is used for link previews (Open Graph tags),
   which need absolute URLs. Set it to your custom domain if you have one. If it is left out, Vercel's
   production domain is used automatically when available.

   **Error monitoring (optional).** Create a second Sentry project for the React app and add its DSN as
   `VITE_SENTRY_DSN` (use the frontend project's DSN, not the backend's). Turn on Prevent Storing of IP Addresses in this project too. Errors are tagged with the deployed commit
   (`VERCEL_GIT_COMMIT_SHA`); keep "Automatically expose System Environment Variables" on in the project settings.

   **Readable stack traces.** Production bundles are minified, so upload source maps at build time: create an
   organization auth token in Sentry (Settings → Auth Tokens) and add it as `SENTRY_AUTH_TOKEN`, marked Sensitive.
   When the token is set the build uploads the maps and removes them from the output; without it nothing is
   uploaded and no maps are generated. A failed upload fails the build. Use `SENTRY_ORG`, `SENTRY_PROJECT` and
   `SENTRY_URL` only if they differ from the defaults. Check a new error after the deploy: its frames should show
   your original file names and lines.

5. Click "Deploy"

---

## Step 5: Verify

1. Frontend: `https://your-project.vercel.app`
2. Test API: `https://habitatiq-backend.onrender.com/api/cities/`

---

## Troubleshooting

### CORS Errors
If the frontend can't reach the backend, set `CORS_ALLOWED_ORIGINS` on the backend to your frontend's exact origin (comma-separated for several):
```
CORS_ALLOWED_ORIGINS = https://your-project.vercel.app
```
For Vercel preview deployments, add `CORS_ALLOWED_ORIGIN_REGEXES` with a pattern such as `^https://your-project-.*\.vercel\.app$`.

### Backend Won't Start
With `DJANGO_DEBUG` unset or `False`, the backend refuses to start if `DJANGO_SECRET_KEY` is missing or `DJANGO_ALLOWED_HOSTS` contains `*`. Set both explicitly.

### Database Not Connected
Check Render logs for database connection errors. Verify Supabase credentials.

### Static Files
Run `python manage.py collectstatic` if needed (or configure whitenoise).

---

## Architecture

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│   User Browser  │ ───► │   Vercel (FE)    │ ───► │   Render (BE)   │
│                 │      │                  │      │                 │
└─────────────────┘      └──────────────────┘      └────────┬────────┘
                                                             │
                                                             ▼
                                                    ┌─────────────────┐
                                                    │  Supabase (DB)  │
                                                    │   PostgreSQL    │
                                                    └─────────────────┘
```