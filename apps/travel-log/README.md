# TravelLog ✈️

[![Build Backend](https://github.com/jacoisrael2/homelab/actions/workflows/build-backend.yaml/badge.svg)](https://github.com/jacoisrael2/homelab/actions/workflows/build-backend.yaml)
[![Build Frontend](https://github.com/jacoisrael2/homelab/actions/workflows/build-frontend.yaml/badge.svg)](https://github.com/jacoisrael2/homelab/actions/workflows/build-frontend.yaml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A mobile-first travel itinerary and budget tracker with multi-currency support. Built as a **DevOps portfolio project** showcasing real-world GitOps, CI/CD, Kubernetes, and modern full-stack skills.

---

## Features

- **Itinerary management** — cities, dates, accommodation, transport per stop
- **Trip timeline** — card-based route view with upcoming/current/completed status
- **Budget tracking** — set total budget per trip, log daily expenses by category
- **Multi-currency** — BRL, EUR, USD (fiat) + USDC, USDT (stablecoins, 1:1 USD)
- **Live conversion** — expense form shows converted amount in base currency as you type
- **Exchange rate cache** — rates fetched from external API and stored in PostgreSQL; never called on every request
- **Visual analytics** — Recharts: pie by category, bar by city, line chart over time
- **Dark / light mode** — system-aware, toggleable
- **Mobile-first** — responsive layout with collapsible sidebar

---

## Architecture

```mermaid
flowchart TD
    User["👤 User (browser / mobile)"]
    Traefik["🔀 Traefik Ingress\nNodePort 80:30350 / 443:31104"]
    FE["🖥️ Next.js 14\nfrontend:3000"]
    BE["⚙️ FastAPI\nbackend:8000"]
    DB["🗄️ PostgreSQL 16\nStatefulSet"]
    PVC["💾 local-path PVC\n10Gi RWO"]

    GH["📦 GitHub"]
    GHCR["📦 GHCR\nghcr.io/jacoisrael2/travel-log-*"]
    GHA["🔧 GitHub Actions\nbuild + push on path change"]
    FluxIR["🔍 FluxCD\nImage Reflector\n(polls GHCR)"]
    FluxIA["✏️ FluxCD\nImage Automation\n(updates Git)"]
    FluxKS["🚀 FluxCD\nKustomize Controller\n(applies manifests)"]

    User --> Traefik
    Traefik -- "/api/*" --> BE
    Traefik -- "/*" --> FE
    FE -- "fetch /api" --> BE
    BE --> DB
    DB --> PVC

    GH -- "git push" --> GHA --> GHCR
    GHCR --> FluxIR --> FluxIA
    FluxIA -- "commit image tag to Git" --> GH
    GH --> FluxKS --> Traefik
```

---

## Tech Stack

| Layer         | Technology                          | Why                                              |
|---------------|-------------------------------------|--------------------------------------------------|
| Frontend      | Next.js 14 (App Router)             | Modern, SSR, mobile-first, interview-relevant    |
| Styling       | Tailwind CSS                        | Utility-first, dark mode, responsive             |
| Charts        | Recharts                            | React-native, composable budget visualizations   |
| Backend       | FastAPI (Python 3.12)               | Fast, async, auto-generates OpenAPI docs         |
| Database      | PostgreSQL 16                       | Proven, ACID, great with SQLAlchemy async        |
| ORM           | SQLAlchemy 2.0 (async) + asyncpg    | Non-blocking, type-safe                          |
| Migrations    | Alembic                             | Schema versioning, runs at container start       |
| Container     | Docker multi-stage builds           | Lean images (~60% smaller with standalone)       |
| Orchestration | Kubernetes v1.29.15 (kubeadm)       | Bare-metal homelab cluster                       |
| Ingress       | Traefik                             | Already running in cluster, native K8s support   |
| GitOps        | FluxCD                              | Image automation, kustomize, health checks       |
| CI/CD         | GitHub Actions                      | Path-filtered builds, GHA cache, GHCR push       |
| Registry      | GHCR                                | Free, integrated with GitHub Actions             |
| Storage (DB)  | local-path (RWO)                    | Fast local disk for PostgreSQL writes            |
| Storage (App) | synology-nfs (RWX)                  | Shared uploads across replicas                   |

---

## Multi-Currency Support

| Type        | Currency       | Code   | Symbol | Notes                          |
|-------------|----------------|--------|--------|--------------------------------|
| Fiat        | Brazilian Real | BRL    | R$     | Base currency for this trip    |
| Fiat        | Euro           | EUR    | €      |                                |
| Fiat        | US Dollar      | USD    | $      |                                |
| Stablecoin  | USD Coin       | USDC   | USDC   | Pegged 1:1 to USD by default   |
| Stablecoin  | Tether         | USDT   | USDT   | Pegged 1:1 to USD by default   |

- Each trip has a **base currency** — all reporting and budget tracking uses this
- Expenses can be logged in **any supported currency**
- Conversion happens at time of logging and is **stored permanently** (historical accuracy)
- Exchange rates are **cached in PostgreSQL** for 24h — no external API call per request
- USDC/USDT custom rate overrides available per trip in currency settings

---

## Repository Structure

```
apps/travel-log/
├── backend/                   # FastAPI application
│   ├── app/
│   │   ├── api/routes/        # trips, destinations, activities, expenses, currencies
│   │   ├── models/            # SQLAlchemy 2.0 models
│   │   ├── schemas/           # Pydantic v2 schemas
│   │   ├── services/          # exchange_rate_service, currency_service
│   │   ├── database/          # async engine, session, Base
│   │   └── main.py            # FastAPI app + CORS + router registration
│   ├── alembic/               # Database migrations
│   ├── schema.sql             # Full DDL (reference)
│   ├── Dockerfile             # Multi-stage build
│   └── requirements.txt
├── frontend/                  # Next.js 14 application
│   ├── app/                   # App Router pages
│   │   └── trips/[id]/        # Trip detail, destinations, expenses, budget
│   ├── components/            # layout, trips, destinations, expenses, currency
│   ├── lib/                   # api.ts, types.ts, utils.ts
│   └── Dockerfile             # Multi-stage build (standalone output)
├── k8s/
│   ├── base/                  # All K8s manifests (namespace → ingress)
│   ├── flux/                  # FluxCD GitRepository, Kustomization, Image Automation
│   └── overlays/              # dev (replicas=1) / prod (replicas=2, higher limits)
└── .github/workflows/         # build-backend.yaml, build-frontend.yaml
```

---

## Getting Started

### Prerequisites

- `kubectl` configured for your cluster
- FluxCD installed in the cluster (`flux-system` namespace)
- GHCR access token (for image pulls in the cluster)

### 1. Create the GHCR pull secret in the cluster

```bash
kubectl create secret docker-registry ghcr-auth \
  --docker-server=ghcr.io \
  --docker-username=jacoisrael2 \
  --docker-password=YOUR_GITHUB_PAT \
  -n flux-system
```

### 2. Update the K8s secret with real credentials

```bash
# Edit k8s/base/secret.yaml — replace 'changeme-replace-before-apply'
kubectl apply -f apps/travel-log/k8s/base/secret.yaml
```

### 3. Apply FluxCD manifests

```bash
kubectl apply -f apps/travel-log/k8s/flux/
```

### 4. Verify

```bash
kubectl get pods -n travel-log
kubectl get kustomization -n flux-system
kubectl get imagepolicy -n flux-system
```

FluxCD will apply the base manifests automatically. The backend runs `alembic upgrade head` on startup to create all tables and seed data.

---

## CI/CD Pipeline

```
git push (main, path: backend/**)
    ↓
GitHub Actions: build-backend.yaml
    → docker build (multi-stage)
    → push ghcr.io/jacoisrael2/travel-log-backend:sha-abc123
    → push ghcr.io/jacoisrael2/travel-log-backend:0.1.0
    ↓
FluxCD Image Reflector
    → detects new tag in GHCR (polls every 1m)
    ↓
FluxCD Image Policy
    → selects latest semver tag ≥ 0.1.0
    ↓
FluxCD Image Automation
    → updates image tag in k8s/base/deployment-backend.yaml
    → commits "chore: update travel-log images" back to Git
    ↓
FluxCD Kustomize Controller
    → detects new commit, applies updated manifests (prune: true)
    ↓
✅ travel-log.jaco.lab live with new version
```

---

## API Documentation

FastAPI auto-generates interactive API docs (accessible inside the cluster):

- **Swagger UI**: `http://travel-log.jaco.lab/api/docs`
- **ReDoc**: `http://travel-log.jaco.lab/api/redoc`
- **OpenAPI JSON**: `http://travel-log.jaco.lab/api/openapi.json`

---

## My Trip

The first real use case for this app — a 28-day route through Europe:

| # | City       | Country  |
|---|------------|----------|
| 1 | Lisboa     | Portugal |
| 2 | Roma       | Italy    |
| 3 | Assisi     | Italy    |
| 4 | Firenze    | Italy    |
| 5 | Padova     | Italy    |
| 6 | Mestre     | Italy    |
| 7 | Venezia    | Italy    |
| 8 | Bergamo    | Italy    |
| 9 | Paris      | France   |
| 10 | Lisboa   | Portugal |
| 11 | Fátima   | Portugal |
| 12 | Brasil   | Brazil   |

**Dates**: April 8 – May 5, 2026 · **Base currency**: BRL

---

## License

MIT © Israel Pinheiro
