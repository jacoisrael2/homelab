# Aplicação de Finanças Pessoais com IA

Este projeto visa desenvolver uma aplicação web completa para gerenciamento de finanças pessoais, incorporando inteligência artificial para classificação de transações e preparada para um ambiente de produção moderno com Kubernetes e GitOps.

## 🧠 Contexto do Projeto

A aplicação é projetada para ser robusta, escalável e fácil de implantar em um ambiente de homelab Kubernetes, utilizando as melhores práticas de desenvolvimento, DevOps e GitOps. Ela se integra com ferramentas como FluxCD para automação de deploy e GitHub Actions para CI/CD.

## 🎯 Objetivos Principais

*   **Gerenciamento Completo:** Gerenciar receitas, despesas e investimentos.
*   **Importação de Dados:** Suporte à importação de extratos financeiros em formatos OFX, CSV e Excel.
*   **Classificação Inteligente:** Classificação automática de transações utilizando Inteligência Artificial (OpenAI API).
*   **Visualização:** Geração de dashboards financeiros intuitivos.
*   **Containerização:** Aplicação totalmente containerizada para portabilidade e escalabilidade.
*   **Automação de Deploy:** Deploy automatizado via GitOps (FluxCD) em Kubernetes.

## 🏗️ Stack Tecnológica

*   **Backend:** Python 3.11, FastAPI, SQLAlchemy, PostgreSQL
*   **Frontend:** React, Tailwind CSS
*   **Inteligência Artificial:** OpenAI API (ou compatível)
*   **Processamento de Arquivos:** `ofxparse`, `pandas`, `openpyxl`
*   **Containerização:** Docker
*   **Orquestração:** Kubernetes, Kustomize
*   **CI/CD:** GitHub Actions
*   **GitOps:** FluxCD

## 🐳 Configuração Local com Docker Compose

Para rodar a aplicação localmente, você pode usar Docker Compose. Certifique-se de ter o Docker e o Docker Compose instalados em sua máquina.

1.  **Clone o repositório:**

    ```bash
    git clone <URL_DO_SEU_REPOSITORIO>
    cd app-financas
    ```

2.  **Variáveis de Ambiente:**

    Crie um arquivo `.env` na raiz do projeto com suas credenciais da OpenAI:

    ```
    OPENAI_API_KEY=sua_chave_api_openai
    ```

3.  **Construa e Inicie os Serviços:**

    ```bash
    docker-compose up --build
    ```

    Isso irá construir as imagens do backend e frontend, iniciar o banco de dados PostgreSQL e os serviços da aplicação.

    *   **Backend:** `http://localhost:8000`
    *   **Frontend:** `http://localhost:80`

## ⚙️ Estrutura do Projeto

```
app-financas/
├── .github/
│   └── workflows/
│       └── ci-cd.yml             # Pipeline CI/CD com GitHub Actions
├── backend/
│   ├── Dockerfile                # Dockerfile para o serviço de backend
│   ├── main.py                   # Aplicação FastAPI
│   ├── models.py                 # Modelos de banco de dados SQLAlchemy
│   ├── schemas.py                # Schemas Pydantic
│   ├── database.py               # Configuração do banco de dados
│   ├── services.py               # Lógica de negócio, processamento de arquivos e IA
│   └── requirements.txt          # Dependências Python
├── frontend/
│   ├── Dockerfile                # Dockerfile para o serviço de frontend
│   ├── nginx.conf                # Configuração Nginx para servir o frontend e proxy para o backend
│   ├── package.json              # Dependências Node.js/React
│   ├── src/
│   │   ├── App.tsx               # Componente principal do React
│   │   └── ...                   # Outros componentes, páginas, etc.
│   └── ...                       # Arquivos de configuração do frontend (tailwind, postcss, vite)
├── k8s/
│   ├── base/
│   │   ├── deployment.yaml       # Deployments de backend e frontend
│   │   ├── service.yaml          # Services para backend e frontend
│   │   ├── ingress.yaml          # Ingress para acesso externo
│   │   └── kustomization.yaml    # Kustomization base
│   └── overlays/
│       ├── dev/
│       │   ├── kustomization.yaml # Kustomization para ambiente de desenvolvimento
│       │   └── patch.yaml         # Patch específico para dev
│       └── prod/
│           ├── kustomization.yaml # Kustomization para ambiente de produção
│           └── patch.yaml         # Patch específico para prod
├── docker-compose.yml            # Configuração para ambiente de desenvolvimento local
└── README.md                     # Este arquivo
```

## ☸️ Deploy em Kubernetes com GitOps (FluxCD)

Esta aplicação é projetada para ser implantada em um cluster Kubernetes utilizando GitOps com FluxCD. O processo envolve a construção de imagens Docker, push para um registry e a atualização automática dos manifests do Kubernetes.

### 1. Containerização

Os `Dockerfiles` para backend e frontend são otimizados com multi-stage builds para criar imagens leves e seguras. As imagens são construídas e enviadas para o GitHub Container Registry (GHCR) ou Docker Hub via GitHub Actions.

### 2. CI/CD (GitHub Actions)

O pipeline de CI/CD (`.github/workflows/ci-cd.yml`) automatiza as seguintes etapas:

*   **Build da Imagem Docker:** Constrói as imagens Docker para backend e frontend.
*   **Tag da Imagem:** As imagens são tagueadas com `latest` e com o `SHA` do commit para versionamento.
*   **Push para Registry:** As imagens são enviadas para o GHCR.
*   **Atualização do Repositório GitOps:** Após o push bem-sucedido, o pipeline atualiza automaticamente a tag da imagem no arquivo `k8s/base/kustomization.yaml` no repositório GitOps. Isso aciona o FluxCD para realizar o deploy.

### 3. GitOps (FluxCD)

O FluxCD monitora o repositório GitOps (onde os manifests do Kubernetes estão localizados) para detectar mudanças. Quando a tag da imagem é atualizada pelo GitHub Actions, o FluxCD sincroniza essas mudanças com o cluster Kubernetes, garantindo que a versão mais recente da aplicação seja implantada automaticamente.

### 4. Kubernetes Manifests (Kustomize)

A estrutura de manifests do Kubernetes utiliza Kustomize para gerenciar configurações específicas de ambiente:

*   **`k8s/base/`**: Contém os manifests base para `Deployment`, `Service` e `Ingress`.
*   **`k8s/overlays/dev/`**: Define configurações específicas para o ambiente de desenvolvimento, como patches para variáveis de ambiente de debug.
*   **`k8s/overlays/prod/`**: Define configurações para o ambiente de produção (a ser implementado, mas a estrutura está pronta).

#### Recursos Kubernetes Incluídos:

*   **Deployment:** Gerencia os containers do backend e frontend, incluindo variáveis de ambiente (carregadas de Secrets) e health checks (liveness/readiness).
*   **Service:** Expõe os serviços de backend e frontend dentro do cluster via `ClusterIP`.
*   **Ingress:** Configura o acesso externo à aplicação, roteando o tráfego para o frontend e o endpoint `/api` para o backend. O hostname (`financas.local`) deve ser configurado no seu DNS ou `/etc/hosts` para testes locais.
*   **Secrets:** Utilizados para armazenar informações sensíveis como `OPENAI_API_KEY` e credenciais do banco de dados (`DATABASE_URL`). Estes devem ser criados manualmente no cluster ou gerenciados por ferramentas como Sealed Secrets.

## 🔐 Segurança (DevOps)

*   **Secrets:** Não expor segredos diretamente no código. Utilizar Kubernetes Secrets para gerenciar credenciais e chaves de API.
*   **Variáveis de Ambiente:** Configurações sensíveis são passadas como variáveis de ambiente para os containers.
*   **Sealed Secrets (Opcional):** Preparado para integração futura com Sealed Secrets para criptografar segredos no Git e descriptografá-los apenas no cluster Kubernetes.

## 📊 Funcionalidades do Aplicativo

*   **Upload de Extratos:** Interface para upload de arquivos OFX, CSV e Excel.
*   **IA para Classificação:** Classificação automática de transações com base em descrições.
*   **Gestão de Investimentos:** (A ser implementado) Módulo para gerenciar investimentos no Brasil e no exterior.
*   **Dashboard Financeiro:** Visão geral das finanças com receitas, despesas e saldo atual.

## 🧠 Inteligência Artificial (Regras)

*   **Classificação Automática:** O módulo de IA classifica transações automaticamente, sugerindo categorias com base em padrões.
*   **Aprendizado Contínuo:** A IA pode aprender com as correções do usuário para melhorar a precisão das classificações futuras.
*   **Insights Financeiros:** Geração de insights e recomendações financeiras personalizadas.

## 🗄️ Banco de Dados

O projeto utiliza PostgreSQL. O `docker-compose.yml` inclui um serviço de PostgreSQL para desenvolvimento local. Para Kubernetes, o banco de dados pode ser provisionado externamente ou rodar dentro do cluster (via StatefulSet ou Helm Chart, a ser implementado conforme a necessidade).

## 🚀 Visão Estratégica

Este projeto é uma demonstração de alto nível de proficiência em DevOps, GitOps, Kubernetes e desenvolvimento de aplicações modernas com IA. Ele serve como um portfólio robusto para vagas internacionais e uma base sólida para um futuro produto SaaS.

**Autor:** Manus AI
