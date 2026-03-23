# 💰 FinanceAI

> Gestão financeira pessoal com inteligência artificial — pronta para Kubernetes, GitOps e CI/CD.

![Stack](https://img.shields.io/badge/Backend-FastAPI%20%2B%20Python-009688?style=flat-square)
![Stack](https://img.shields.io/badge/Frontend-React%20%2B%20Tailwind-61DAFB?style=flat-square)
![Stack](https://img.shields.io/badge/Deploy-Kubernetes%20%2B%20FluxCD-326CE5?style=flat-square)
![Stack](https://img.shields.io/badge/AI-OpenAI%20GPT--4o--mini-412991?style=flat-square)

---

## ✨ Funcionalidades

- **Gestão de transações** — receitas, despesas e transferências com categorização
- **Importação de extratos** — OFX, QFX, CSV, Excel com deduplicação automática
- **Classificação por IA** — transações classificadas automaticamente via OpenAI
- **Investimentos** — portfólio BR (Tesouro, CDB, Ações, FII) + internacional (Stocks, ETF, Cripto)
- **Dashboard** — gráficos de evolução mensal e breakdown por categoria
- **AI Insights** — análise personalizada mensal com alertas e sugestões
- **Auth JWT** — registro e login com categorias padrão criadas automaticamente

---

## 🏗️ Arquitetura

```
financeai/
├── backend/          # FastAPI + SQLAlchemy + PostgreSQL
├── frontend/         # React + Tailwind + Vite
├── k8s/
│   ├── base/         # Manifests base (Deployment, Service, Ingress)
│   └── overlays/
│       ├── dev/      # Overlay desenvolvimento
│       └── prod/     # Overlay produção (HA, recursos maiores)
├── flux/             # FluxCD GitRepository + Kustomization
└── .github/
    └── workflows/    # CI/CD: lint → build → push → update tag
```

---

## 🚀 Setup Local (sem Docker)

### Pré-requisitos
- Python 3.12+
- Node.js 20+
- PostgreSQL 15+

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edite .env com sua DATABASE_URL e OPENAI_API_KEY

uvicorn app.main:app --reload
# API disponível em http://localhost:8000
# Docs em http://localhost:8000/api/docs
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# App disponível em http://localhost:3000
```

---

## 🐳 Docker Compose (recomendado para dev)

```bash
# Na raiz do projeto
cp backend/.env.example .env
# Edite .env com OPENAI_API_KEY

docker compose up -d

# Aguarde os serviços subirem
docker compose ps

# Logs
docker compose logs -f backend
```

| Serviço   | URL                        |
|-----------|----------------------------|
| Frontend  | http://localhost:3000       |
| Backend   | http://localhost:8000       |
| API Docs  | http://localhost:8000/api/docs |
| PostgreSQL| localhost:5432              |

---

## ☸️ Deploy no Kubernetes

### 1. Criar namespace e secrets

```bash
kubectl create namespace financeai

# Criar secret com credenciais reais
kubectl create secret generic financeai-secrets \
  --namespace financeai \
  --from-literal=DATABASE_URL="postgresql+asyncpg://user:pass@host:5432/financeai" \
  --from-literal=SECRET_KEY="sua-chave-secreta-min-32-chars" \
  --from-literal=OPENAI_API_KEY="sk-..."
```

### 2. Deploy via Kustomize (manual)

```bash
# Desenvolvimento
kubectl apply -k k8s/overlays/dev

# Produção
kubectl apply -k k8s/overlays/prod

# Verificar
kubectl get pods -n financeai
kubectl get ingress -n financeai
```

### 3. Alterar hostname do Ingress

Edite `k8s/base/ingress.yaml` e troque `financeai.local` pelo seu domínio real.

Para HTTPS com cert-manager adicione as annotations:

```yaml
annotations:
  cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
    - hosts: [financeai.seudominio.com]
      secretName: financeai-tls
```

---

## 🔄 FluxCD (GitOps)

### 1. Configurar acesso ao repositório

```bash
# Criar secret com seu GitHub PAT (com permissão repo)
kubectl create secret generic financeai-github-token \
  --namespace flux-system \
  --from-literal=username=git \
  --from-literal=password=ghp_SEU_TOKEN_AQUI
```

### 2. Substituir URL do repositório

Edite `flux/gitops.yaml` e troque `YOUR_GITHUB_USER` pelo seu usuário GitHub.

### 3. Aplicar manifests FluxCD

```bash
kubectl apply -f flux/gitops.yaml

# Verificar sync
flux get kustomizations
flux get sources git
```

### 4. Fluxo GitOps completo

```
Push para main
    ↓
GitHub Actions (CI/CD)
    ↓ lint + build + push image → GHCR
    ↓ kustomize edit set image → atualiza tag no repositório
    ↓ git commit + push
FluxCD detecta mudança (1 min)
    ↓ kubectl apply -k k8s/overlays/dev ou prod
    ↓ Deployment rolling update automático
```

---

## ⚙️ CI/CD (GitHub Actions)

O pipeline em `.github/workflows/ci-cd.yml` executa:

| Etapa | Trigger | Ação |
|-------|---------|------|
| Lint backend | todo push/PR | ruff check |
| Build frontend | todo push/PR | npm run build |
| Build & Push Docker | push main/tags | build multi-stage + push GHCR |
| Update GitOps tag | push main → overlay dev | kustomize edit + commit |
| Update GitOps tag | push tag v* → overlay prod | kustomize edit + commit |

### Configurar no GitHub

1. Vá em **Settings → Actions → Workflow permissions** → habilite *Read and write permissions*
2. Substitua `YOUR_GITHUB_USER` nos arquivos de kustomization

### Tagging para produção

```bash
git tag v1.0.0
git push origin v1.0.0
# CI/CD faz build e atualiza overlay/prod automaticamente
```

---

## 🔐 Segurança

### Secrets no Kubernetes

Para produção, use [Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets):

```bash
# Instalar kubeseal
brew install kubeseal

# Criptografar secret
kubectl create secret generic financeai-secrets \
  --dry-run=client -o yaml | \
  kubeseal --format yaml > k8s/base/sealed-secret.yaml

# Commitar sealed-secret.yaml com segurança (chave pública)
```

Ou use [External Secrets Operator](https://external-secrets.io/) com Vault/AWS SSM.

---

## 📡 API Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/auth/register` | Criar conta |
| POST | `/api/auth/login` | Login |
| GET | `/api/transactions` | Listar transações |
| POST | `/api/transactions` | Criar transação |
| POST | `/api/imports/upload` | Importar extrato |
| GET | `/api/dashboard/summary` | Resumo financeiro |
| GET | `/api/dashboard/monthly-trend` | Tendência mensal |
| GET | `/api/ai/insights` | Insights de IA |
| GET | `/api/investments` | Listar investimentos |

Documentação interativa: `http://localhost:8000/api/docs`

---

## 🌍 Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `DATABASE_URL` | URL PostgreSQL async | obrigatório |
| `SECRET_KEY` | Chave JWT (min 32 chars) | obrigatório |
| `OPENAI_API_KEY` | Chave API OpenAI | opcional |
| `OPENAI_MODEL` | Modelo OpenAI | `gpt-4o-mini` |
| `AI_ENABLED` | Habilitar IA | `true` |
| `ENVIRONMENT` | `development` ou `production` | `development` |
| `ALLOWED_ORIGINS` | CORS origins (vírgula) | localhost |

---

## 🛠️ Tecnologias

**Backend:** Python 3.12 · FastAPI · SQLAlchemy (async) · PostgreSQL · asyncpg · Pydantic v2 · JWT · OpenAI SDK · ofxparse · pandas

**Frontend:** React 18 · TypeScript · Tailwind CSS · Vite · Recharts · Zustand · Axios · React Router v6

**DevOps:** Docker multi-stage · Kubernetes · Kustomize · FluxCD · GitHub Actions · GHCR

---

## 📄 Licença

MIT © Israel
