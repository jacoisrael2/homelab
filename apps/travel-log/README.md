# TravelLog

[![Build](https://github.com/jacoisrael2/homelab/actions/workflows/travel-log.yml/badge.svg)](https://github.com/jacoisrael2/homelab/actions/workflows/travel-log.yml)

A mobile-first trip itinerary and budget tracker with multi-currency support. It started as a tool for my own
trip planning and doubles as a realistic stateful workload for the cluster: an API, a server-rendered frontend,
a PostgreSQL StatefulSet, scheduled backups and a CI pipeline that publishes container images.

## Features

- **Itinerary:** cities, dates, accommodation and transport per stop, shown as a timeline
- **Multi-currency budgets:** an independent budget per currency for each trip
- **Multi-currency expenses:** log in any currency; the conversion to the trip's base currency is stored with the expense
- **Daily limit:** remaining balance divided by remaining days, compared with what was spent today
- **Scheduled charges:** track upcoming card debits so the available balance reflects them
- **Document vault:** passports, visas, tickets and confirmations stored in PostgreSQL, viewable inline
- **Local food suggestions:** typical dishes per city, filtered by dietary restrictions, generated through an LLM API (optional)
- **Analytics:** spending by category, by city and over time
- **Exchange rates:** fetched from an external API and cached in PostgreSQL, never on every request
- Dark and light themes, responsive layout

## Architecture

```mermaid
flowchart TD
    User["User (browser / mobile)"]
    Traefik["Traefik ingress"]
    FE["Next.js frontend"]
    BE["FastAPI backend"]
    DB["PostgreSQL 16<br/>StatefulSet"]
    PVC["local-path PVC"]
    GHA["GitHub Actions"]
    GHCR["GHCR images"]

    User --> Traefik
    Traefik -- "/api/*" --> BE
    Traefik -- "/*" --> FE
    BE --> DB --> PVC
    GHA -- "build and push" --> GHCR
    GHCR -. "image tag in k8s manifests" .-> Traefik
```

## Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14 (App Router), Tailwind CSS, Recharts |
| Backend | FastAPI (Python 3.12), SQLAlchemy 2 async, asyncpg, Alembic migrations |
| Database | PostgreSQL 16 on a local-path volume |
| Containers | Multi-stage Docker builds |
| Orchestration | Kubernetes on Talos Linux, Kustomize base and overlays (dev: 1 replica, prod: 2) |
| Ingress | Traefik |
| CI | GitHub Actions with path filters, GHCR registry |
| Shared storage | Static NFS volume for uploads |

## Repository layout

```text
travel-log/
├── backend/            # FastAPI app: routes, models, schemas, services, Alembic migrations
├── frontend/           # Next.js app: pages, components, API client
├── docker-compose.yml  # local development stack
└── k8s/
    ├── base/           # namespace, Deployments, Services, Ingress, PostgreSQL, PVCs, backup CronJob
    └── overlays/       # dev and prod
```

## Run locally

```bash
git clone https://github.com/jacoisrael2/homelab
cd homelab/apps/travel-log
docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| API | http://localhost:8000/api |
| Swagger UI | http://localhost:8000/api/docs |

The backend runs `alembic upgrade head` on startup, so the schema is created automatically.

## Deploy to Kubernetes

```bash
# image pull secret for GHCR and application secrets (created out of band, never committed)
kubectl create namespace travel-log
kubectl -n travel-log create secret docker-registry ghcr-auth \
  --docker-server=ghcr.io --docker-username=<user> --docker-password=<token>
kubectl -n travel-log create secret generic travel-log-secret \
  --from-literal=DATABASE_URL='postgresql+asyncpg://<user>:<password>@<host>:5432/travellog' \
  --from-literal=ANTHROPIC_API_KEY='<optional>'

kubectl apply -k k8s/overlays/prod
kubectl -n travel-log get pods
```

## CI pipeline

The workflow `.github/workflows/travel-log.yml` builds the backend and frontend images when their paths change and
pushes them to GHCR, tagged with the commit SHA (or the version for `travel-log/v*` tags). The frontend bakes the
public API URL in at build time, so changing the ingress port requires a rebuild.

## Multi-currency model

- Each trip has a base currency used for budgets and reports.
- Expenses can be logged in any supported currency (BRL, EUR, USD, USDC, USDT).
- The conversion is computed when the expense is logged and stored with it, so historical totals do not drift.
- Exchange rates are cached for 24 hours. Stablecoin rates can be overridden per trip.

## Configuration

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | yes | PostgreSQL async connection string |
| `CORS_ORIGINS` | yes | JSON array of allowed origins |
| `EXCHANGE_RATE_API_KEY` | no | ExchangeRate-API key; falls back to the open API |
| `EXCHANGE_RATE_CACHE_HOURS` | no | Rate cache duration (default 24) |
| `ANTHROPIC_API_KEY` | no | Only for the food-suggestion feature |

## Documents and AI suggestions

- Documents (PDF and common image formats, up to 20 MB each) are stored as binary data in PostgreSQL, so no object
  storage is needed. Thumbnails are generated server-side.
- Food suggestions are cached for 24 hours per city to limit API calls. Dietary restrictions are part of the prompt,
  and dishes that break them are flagged as unsafe.

## License

MIT
