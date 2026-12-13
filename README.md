# Worker Service

Isolated microservice that tracks **laundry staff daily tasks** for Love Laundry.

## What it records

- **Worker registry** — name, department/role, phone, active status.
- **Daily task logs** — per worker per day:
  - Shift & attendance (present / half day / absent / leave), check-in / check-out, overtime.
  - Work done broken down by task type: washing, pressing (ironing), folding, packing, dry cleaning, stain treatment, machine cleaning, delivery support and other ad-hoc tasks — each with quantity + unit (pieces / kg / loads).
  - Weight of laundry handled (kg).
  - Quality issues: rewash count, damaged items, customer complaints.
  - Machines/equipment used, chemicals/consumables used.
  - Supervisor notes and a computed productivity figure (pieces per hour).

## Security

- Same JWT bearer authentication as the other services (`JWT_SECRET` shared with user-service).
- Role based access control (`ADMIN`, `MANAGER`, `STAFF`).
- All worker/task data is encrypted at rest with AES-256-GCM envelope encryption (`MASTER_KEY`).

## Environment variables

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | MongoDB / PostgreSQL / SQLite connection URL |
| `MONGODB_MAIN_URI` / `MONGODB_MAIN_DB` | Production source-of-truth database |
| `JWT_SECRET` | Shared JWT signing secret |
| `MASTER_KEY` | Master key for field-level encryption |
| `ALLOWED_ORIGINS` | CORS origins |

## Run locally

```bash
uv sync
uvicorn src.worker_service.main:app --reload --port 8003
```

## Docker & VPS deployment

`Dockerfile`, `.dockerignore`, `docker-compose.yml` and `.env.example` are
provided. The container joins the shared `lovelaundry` Docker network as
`workers-backend`, the hostname the front-end nginx configs proxy to.

```bash
cp .env.example .env   # set real values (JWT_SECRET, MASTER_KEY, DATABASE_URL, ...)
docker compose up -d --build
```

The service binds `127.0.0.1:${PORT:-8004}` → `8000`; front it with a host
reverse proxy for TLS. GitHub Actions deploys on push to `main`:

- **Vercel** — when `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`
  secrets are configured.
- **Any VPS** (Hostinger, AWS EC2, ...) — when `VPS_HOST`, `VPS_USER` and
  `VPS_SSH_KEY` secrets are set (`VPS_PORT` optional, default 22). The
  workflow rsyncs the repository to `VPS_DEPLOY_PATH` (variable, default
  `/opt/<repo>`) and runs `docker compose up -d --build --wait`. The server
  needs Docker Engine + the Compose plugin, and a `.env` file in the deploy
  directory — deploys never overwrite it.

---
BEYOND Software Creation by T.D Rasindu Dulshan Siriwardhana
