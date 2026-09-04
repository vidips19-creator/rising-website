# RisingCompute Website

some change

The marketing site for **RisingCompute** — IP cores for AI, space, and robotics.

- **Backend:** Django 5 + Django REST Framework + PostgreSQL
- **Frontend:** Vue 3 + Vite + Vue Router
- **Deployment:** any WSGI host (gunicorn + nginx) + a static-file host for the SPA

---

## Layout

```
rising-web/
├── backend/                  # Django project
│   ├── risingcompute/        # Project settings, urls, wsgi, asgi
│   ├── api/                  # The "api" app — models, views, serializers, admin
│   │   └── migrations/       # Schema + seed data
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/                 # Vue 3 SPA (Vite)
│   ├── src/
│   │   ├── components/
│   │   ├── views/
│   │   ├── router/
│   │   ├── api/
│   │   └── assets/styles/
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
├── DATABASE_SETUP.md         # PostgreSQL install + provisioning
├── design-document.md        # Empty template (origin)
├── filled_design_document.md # Founder-filled version
└── final_design_document.md  # Build-ready spec (source of truth)
```

---

## Quick start (development)

You'll need: Python 3.11+, Node 20+, PostgreSQL 14+.

### 1. Provision the database

Follow [DATABASE_SETUP.md](./DATABASE_SETUP.md). At the end of it you should have:

- a running PostgreSQL with a database called `risingcompute`
- a user called `risingcompute` with a strong password
- a `DATABASE_URL` you can paste into `backend/.env`

### 2. Run the backend

```bash
cd backend
cp .env.example .env                         # then edit DATABASE_URL + SECRET_KEY
python -m venv .venv
source .venv/bin/activate                    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate                     # also seeds products, founders, blog posts
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

Backend lives at `http://127.0.0.1:8000`. Useful URLs:

- `http://127.0.0.1:8000/admin/` — Django admin (manage products, blog, openings, submissions)
- `http://127.0.0.1:8000/api/health/` — uptime check
- `http://127.0.0.1:8000/api/products/` — JSON list of IP cores
- `http://127.0.0.1:8000/api/founders/` — founder profiles
- `http://127.0.0.1:8000/api/posts/` — blog post list

### 3. Run the frontend

```bash
cd frontend
cp .env.example .env                         # optional in dev (proxy handles it)
npm install
npm run dev
```

Frontend lives at `http://127.0.0.1:5173`. Vite proxies `/api/*` to Django on `:8000`, so the SPA and backend behave as same-origin during dev.

### 4. Sign in to admin and check

Visit `http://127.0.0.1:8000/admin/`, sign in with the superuser you created, and verify that **Products**, **Founders**, and **Blog posts** are all populated by the seed migration.

Open `http://127.0.0.1:5173/` — you should see the RisingCompute homepage with three product cards and three blog teasers loaded from the API.

---

## API contract

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health/` | Service uptime |
| GET | `/api/products/` | List published products |
| GET | `/api/products/<slug>/` | Single product |
| GET | `/api/founders/` | Founder profiles for the About page |
| GET | `/api/posts/` | List published blog posts |
| GET | `/api/posts/<slug>/` | Single post |
| GET | `/api/jobs/` | Open roles |
| POST | `/api/contact/` | Submit the contact / evaluation form |
| POST | `/api/newsletter/` | Newsletter signup |
| POST | `/api/apply/` | Job application (multipart, supports CV upload) |

Content `GET`s are not rate-limited. The three submission endpoints are, per
anonymous IP: contact and newsletter 20/hour, apply 10/hour (tunable via
`THROTTLE_*` env vars).

`GET /api/health/` also reports database state, so a deployment whose app boots
but can't reach its database is visible without reading logs:

```json
{"status": "ok", "service": "risingcompute-api", "database": "ok"}
```

It answers `503` with `"database": "unreachable"` (bad `DATABASE_URL`, TLS
refused, connection limit) or `"migrations-pending"` (connected, but
`manage.py migrate` was never run against that database).

---

## Deployment — Vercel

Two Vercel projects off the same repo, distinguished by **Root Directory**:

| Project | Root Directory | Domain |
| --- | --- | --- |
| `rising-web-backend` | `backend` | `backend.risingcompute.in` |
| `rising-web-frontend` | `frontend` | `risingcompute.in` |

Each root has its own `vercel.json`, so both are reproducible from the repo.

**Backend project — required environment variables:**

| Variable | Value |
| --- | --- |
| `DJANGO_SECRET_KEY` | a real 50-char random string |
| `DJANGO_DEBUG` | `False` |
| `DATABASE_URL` | a **managed** Postgres URL (Neon, Supabase, RDS…) |

`DJANGO_ALLOWED_HOSTS` and the CORS/CSRF origin lists have working defaults;
`.vercel.app` hosts and `rising-web-frontend*.vercel.app` origins are always
allowed, so preview deployments work without extra config.

> **The database must be reachable from Vercel.** A `127.0.0.1` / localhost
> `DATABASE_URL` cannot work from a serverless function — that is what makes
> every content endpoint 500 while `/api/health/` still answers.

Migrations don't run on Vercel. Apply them from your machine, pointed at the
same database, before or just after the first deploy:

```bash
cd backend
DATABASE_URL='<the same managed Postgres URL>' python manage.py migrate
DATABASE_URL='<...>' python manage.py createsuperuser
```

Then confirm the deployment is actually healthy:

```bash
curl -s https://backend.risingcompute.in/api/health/
```

**Frontend project:** set `VITE_API_BASE_URL=https://backend.risingcompute.in`
(and `PRERENDER_API_BASE` to the same). `frontend/vercel.json` handles the SPA
history-mode fallback and asset caching.

Notes on the serverless runtime:

- Uploaded CVs go to `/tmp`, which is **ephemeral** — a file saved by one
  invocation is gone on the next. Wire `DEFAULT_FILE_STORAGE` to a blob store
  (Vercel Blob, S3) before relying on `/api/apply/` attachments.
- Write throttles use per-instance memory, so they are approximate across
  instances. Point `CACHES` at Redis/Memcached if you need them exact.

---

## Deployment — gunicorn + nginx (alternative)

**Backend (Django):**

1. Provision a VM (Ubuntu 22+) and follow [DATABASE_SETUP.md](./DATABASE_SETUP.md).
2. Set `DJANGO_DEBUG=False`, a real `DJANGO_SECRET_KEY`, real `DJANGO_ALLOWED_HOSTS`, and a real `DATABASE_URL` in `backend/.env`.
3. `pip install -r requirements.txt`
4. `python manage.py migrate && python manage.py collectstatic --noinput`
5. Run with gunicorn behind nginx:
   ```bash
   gunicorn risingcompute.wsgi:application --bind 0.0.0.0:8000 --workers 3
   ```
6. Point nginx at gunicorn for `/api/` and `/admin/`, and serve `/static/` from `backend/staticfiles/`.

**Frontend (Vue SPA):**

1. Set `VITE_API_BASE_URL=https://backend.risingcompute.in` and `PRERENDER_API_BASE=https://backend.risingcompute.in` in Vercel.
2. `npm run build` → runs `vite build`, then prerenders every route (home, products, product details, blog, blog posts, etc.) into real static HTML via `scripts/prerender.mjs`, and emits `dist/sitemap.xml`, `dist/robots.txt`, `dist/llms.txt`.
   - Prerendering is best-effort: if the API is unreachable or the build host has no working Chromium, the build logs a warning, ships the plain SPA, and still writes the three SEO files. It never fails the deploy. Set `PRERENDER=0` to skip it deliberately.
   - For the full crawler-visible HTML, the backend API must be reachable during the build — it fetches live products/posts to know which routes to prerender. By default it hits `http://127.0.0.1:8000` (override with `PRERENDER_API_BASE=...`).
   - Prerendering exists so search engines and AI/LLM crawlers (most of which don't execute JavaScript) see real page content instead of an empty SPA shell. See `frontend/src/composables/useSeo.js` for the per-page meta/JSON-LD logic captured by the prerender step.
   - If you ever need the old JS-only build (no backend required), use `npm run build:spa-only`.
3. Serve the `dist/` folder from any static host (nginx, Vercel, Cloudflare Pages, Netlify, S3+CloudFront). Make sure unknown paths fall back to `index.html` (SPA history mode).

---

## Editing content

All marketing content is editable from the Django admin:

- **Products** — name, tagline, summary, description, benefits, features, spec table (JSON).
- **Founders** — bios, photo URLs, LinkedIn.
- **Blog posts** — title, excerpt, markdown body, category, author.
- **Job openings** — open / closed, description, location.
- **Submissions** — Contact submissions, Newsletter signups, Job applications all show up here for triage.

The seed migration (`api/migrations/0002_seed_initial_data.py`) populates the initial copy. Re-running migrations does not overwrite edits you've made in the admin (it uses `update_or_create`, so it will re-sync defaults — edit copy in the admin to make changes stick).

---

## Brand reference

Aligned with the company core values — **Fast · Reliable · Robust**.

- Primary: `#0B1437` (Deep Space Indigo)
- Surface: `#1A2347` (Slate Navy)
- Accent: `#00E5FF` (Accelerate Cyan)
- Text: `#F4F6FB` (Mist)
- Type: Inter + JetBrains Mono
- Default theme: dark
- Motion: subtle (fade-ins, hover lifts, one animated hero datapath). Respects `prefers-reduced-motion`.

---

## License

Proprietary. © RisingCompute Pvt Ltd.
