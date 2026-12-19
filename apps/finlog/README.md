# FinLog

Personal finance tracker with statement import and AI-assisted categorization. It is a full-stack application
used as a realistic workload for the cluster: a stateless API, a React frontend, PostgreSQL, container images
built in CI and Kustomize overlays per environment.

![Backend](https://img.shields.io/badge/Backend-FastAPI%20%2B%20Python-009688?style=flat-square)
![Frontend](https://img.shields.io/badge/Frontend-React%20%2B%20Tailwind-61DAFB?style=flat-square)
![Deploy](https://img.shields.io/badge/Deploy-Kubernetes%20on%20Talos-326CE5?style=flat-square)

## Features

- Income, expense and transfer tracking with categories
- Statement import (OFX, QFX, CSV, Excel) with automatic de-duplication
- Optional AI classification of transactions and monthly insights through the OpenAI API
- Investment portfolio (Brazilian and international assets)
- Dashboard with monthly trend and category breakdown
- JWT authentication

## Layout

```text
finlog/
├── backend/            # FastAPI, SQLAlchemy (async), PostgreSQL
├── frontend/           # React, TypeScript, Tailwind, Vite
├── docker-compose.yml  # local development stack
└── k8s/
    ├── base/           # Deployments, Services, Ingress, PostgreSQL
    └── overlays/       # dev and prod Kustomize overlays
```

## Run locally

```bash
cp backend/.env.example .env      # set DATABASE_URL, SECRET_KEY and, optionally, OPENAI_API_KEY
docker compose up -d
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| API | http://localhost:8000 |
| API docs | http://localhost:8000/api/docs |

## Deploy to Kubernetes

```bash
kubectl create namespace finlog
kubectl -n finlog create secret generic finlog-secrets \
  --from-literal=DATABASE_URL='postgresql+asyncpg://<user>:<password>@<host>:5432/finlog' \
  --from-literal=SECRET_KEY='<random string, at least 32 characters>' \
  --from-literal=OPENAI_API_KEY='<optional>'

kubectl apply -k k8s/overlays/prod
kubectl -n finlog rollout status deploy/finlog-backend
```

The Ingress uses the `traefik` class. In the lab, images are built by GitHub Actions
(`.github/workflows/finlog-backend.yml` and `finlog-frontend.yml`), published to GHCR and rolled out by
updating the image tag with `kustomize edit set image`.

Secrets are created out of band and never committed. For a production-grade setup, use Sealed Secrets or the
External Secrets Operator backed by Vault.

## Configuration

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | Async PostgreSQL URL | required |
| `SECRET_KEY` | JWT signing key (32+ characters) | required |
| `OPENAI_API_KEY` | Enables AI features | optional |
| `OPENAI_MODEL` | Model used for AI features | `gpt-4o-mini` |
| `AI_ENABLED` | Toggle AI features | `true` |
| `ALLOWED_ORIGINS` | Comma-separated CORS origins | localhost |

## API overview

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login` | Create an account, sign in |
| GET, POST | `/api/transactions` | List and create transactions |
| POST | `/api/imports/upload` | Import a statement |
| GET | `/api/dashboard/summary`, `/api/dashboard/monthly-trend` | Dashboard data |
| GET | `/api/ai/insights` | AI-generated insights |
| GET | `/api/investments` | Investment portfolio |

## Stack

- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2 (async), asyncpg, Pydantic v2, pandas, ofxparse
- **Frontend:** React 18, TypeScript, Tailwind CSS, Vite, Recharts, Zustand
- **Delivery:** multi-stage Docker builds, Kustomize, GitHub Actions, GHCR

## License

MIT
