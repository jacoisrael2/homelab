# Travel Budget & Itinerary Manager – Eurotrip 2026

A production-oriented portfolio project that combines **software engineering**, **data modeling**, and **DevOps delivery** around a real travel use case: planning and tracking a Eurotrip across Portugal, Italy, Switzerland, and France.

## Why this project exists

This application is designed to help a Network Engineer transition into DevOps by demonstrating practical experience with:

- Python application design
- Streamlit-based product delivery
- PostgreSQL data modeling
- Docker containerization
- Kubernetes deployment
- GitOps with FluxCD
- CI/CD with GitHub Actions
- Configuration, secrets, and environment promotion with Kustomize

## Core features

- Dashboard with total budget, spent, remaining balance, and expense trends
- Daily expense tracking with multi-currency support (EUR, USD, BRL)
- Cached currency conversion into EUR as the base reporting currency
- Itinerary planner with activities, churches, notes, and reflections
- Smart grouping of activities by area/neighborhood to reduce transport costs
- Reporting by city and category
- Optional FastAPI service stub for future API separation

## Architecture overview

```text
┌──────────────────────────────┐
│         Streamlit UI         │
│ Dashboard / Expenses / Plan  │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│       Service Layer          │
│ TripService / CurrencySvc    │
│ PlannerService / SeedService │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│ SQLAlchemy ORM + Repository  │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│         PostgreSQL           │
└──────────────────────────────┘

Delivery stack:
GitHub Actions -> GHCR -> FluxCD -> Kustomize -> Kubernetes -> Traefik Ingress
```

## Project structure

```text
travel-budget-app/
├── app/
│   ├── api/
│   ├── components/
│   ├── database/
│   ├── models/
│   ├── pages/
│   ├── services/
│   ├── config.py
│   └── main.py
├── docker/
│   └── Dockerfile
├── k8s/
│   ├── base/
│   ├── overlays/
│   │   ├── dev/
│   │   └── prod/
│   └── flux/
├── scripts/
│   └── schema.sql
├── .github/workflows/
│   └── ci.yml
├── requirements.txt
└── README.md
```

## Data model

Main tables:

- `users`
- `trips`
- `expenses`
- `itinerary_days`
- `activities`
- `currency_rates`

### Design decisions

- Store both original amount and converted EUR amount for reliable reporting
- Keep exchange rates historically cached by day
- Separate itinerary days from activities for easier calendar and map rendering
- Keep reflections and church visits in itinerary records to support the spiritual mode

## Local development

### 1. Clone the repository

```bash
git clone https://github.com/your-user/travel-budget-app.git
cd travel-budget-app
cp .env.example .env
```

### 2. Start PostgreSQL

```bash
docker run --name travel-postgres \
  -e POSTGRES_DB=travel_budget \
  -e POSTGRES_USER=travel \
  -e POSTGRES_PASSWORD=travel \
  -p 5432:5432 -d postgres:16
```

### 3. Create virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app/main.py
```

## Docker

Build image:

```bash
docker build -t travel-budget-app:local -f docker/Dockerfile .
```

Run image:

```bash
docker run --rm -p 8501:8501 --env-file .env travel-budget-app:local
```

## Kubernetes deployment

### Base resources

The base layer contains:

- Namespace
- ConfigMap
- Secret
- PostgreSQL StatefulSet and Service
- Application Deployment and Service
- Traefik Ingress

Apply manually:

```bash
kubectl apply -k k8s/overlays/dev
```

## GitOps with FluxCD

Install Flux in the cluster and point it to your repository:

```bash
flux bootstrap github \
  --owner=your-user \
  --repository=travel-budget-app \
  --branch=main \
  --path=./k8s/flux
```

Then apply the Flux source and kustomization files from `k8s/flux/`.

## CI/CD workflow

The GitHub Actions pipeline performs:

1. Dependency installation
2. Linting with Ruff
3. Import smoke test
4. Docker image build
5. Push to GitHub Container Registry
6. Update of the production overlay image reference

## Production-readiness highlights

- Modular code structure
- Typed domain enums
- Cached exchange-rate strategy
- Health checks in container and Kubernetes
- Kustomize overlays for environment promotion
- GitOps-friendly manifest layout
- Non-root container user
- Explicit resource requests and limits

## Good interview talking points

- Why GitOps improves operational consistency
- Why StatefulSets are used for databases
- Trade-offs of embedding Streamlit directly in production
- Why exchange rates are cached for financial traceability
- How Kustomize overlays support dev/prod parity
- How Traefik simplifies ingress in a homelab Kubernetes cluster

## Recommended next improvements

- Add Alembic migrations
- Add authentication and RBAC
- Split FastAPI backend from Streamlit frontend
- Add Redis for rate caching
- Add Prometheus metrics and Grafana dashboards
- Add backup and restore jobs for PostgreSQL
- Add SOPS or External Secrets for secret management
- Add unit and integration tests

## Portfolio framing

This project is intentionally practical. It proves the ability to design a data-backed app, package it in Docker, ship it to Kubernetes, and manage it through GitOps — all around a real user workflow rather than a toy example.
