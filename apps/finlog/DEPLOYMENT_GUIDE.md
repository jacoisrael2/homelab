# Guia de Deploy: FinLog no Kubernetes com GitOps

Este documento detalha o processo de deploy da aplicação FinLog em um cluster Kubernetes, utilizando as melhores práticas de GitOps com FluxCD, CI/CD com GitHub Actions e integração com o ambiente de homelab do usuário, incluindo Traefik e Synology CSI.

## 1. Introdução ao FinLog

O FinLog é uma aplicação de finanças pessoais com inteligência artificial, desenvolvida com um backend em **FastAPI** (Python) e um frontend em **React** com **Tailwind CSS**. A aplicação é totalmente containerizada e otimizada para deploy em ambientes Kubernetes, com foco em automação e escalabilidade.

## 2. Pré-requisitos

Antes de iniciar o deploy, certifique-se de que os seguintes pré-requisitos estejam configurados em seu ambiente:

*   **Cluster Kubernetes:** Um cluster Kubernetes funcional (como o seu homelab com `k8s-master` e `k8s-worker01`).
*   **`kubectl`:** Ferramenta de linha de comando para interagir com o cluster Kubernetes.
*   **Docker:** Instalado em sua máquina Pop!_OS para construir e enviar imagens Docker.
*   **Git:** Instalado para clonar o repositório e gerenciar as alterações.
*   **GitHub Account:** Com acesso ao repositório `https://github.com/jacoisrael2` para armazenar as imagens Docker (GHCR) e o código do projeto.
*   **GitHub Personal Access Token (PAT):** Um PAT com permissões `repo` e `write:packages` para o GitHub Container Registry (GHCR) e permissões para push no repositório GitOps. Este PAT será usado no GitHub Actions (`secrets.GITOPS_TOKEN`) e localmente (`CR_PAT`).
*   **FluxCD:** Instalado e configurado no seu cluster Kubernetes para monitorar o repositório GitOps.
*   **Traefik Ingress Controller:** Instalado no seu cluster para gerenciar o roteamento de tráfego externo.
*   **Synology CSI Driver:** Instalado no seu cluster para provisionamento de volumes persistentes NFS (para uploads).
*   **Local Path Provisioner:** Instalado no seu cluster para provisionamento de volumes persistentes locais (para PostgreSQL).
*   **Chave de API OpenAI:** Uma chave de API válida para o serviço de classificação de IA.

## 3. Configuração do Projeto

### 3.1. Clonar o Repositório

Primeiro, clone o repositório do projeto FinLog para sua máquina Pop!_OS:

```bash
git clone https://github.com/jacoisrael2/finlog.git # Substitua pelo seu repositório real
cd finlog
```

### 3.2. Variáveis de Ambiente Local (`.env`)

Para o desenvolvimento local com `docker-compose`, crie um arquivo `.env` na raiz do projeto (`finlog/.env`) com sua chave de API da OpenAI:

```
OPENAI_API_KEY=sua_chave_api_openai_aqui
```

Para o deploy em Kubernetes, as chaves serão gerenciadas via Kubernetes Secrets (veja Seção 4.1).

## 4. Construção e Push das Imagens Docker (Pop!_OS)

As imagens Docker do backend e frontend serão construídas em sua máquina Pop!_OS e enviadas para o GitHub Container Registry (GHCR) em `ghcr.io/jacoisrael2/`.

1.  **Torne o script executável:**

    ```bash
    chmod +x build-and-push.sh
    ```

2.  **Execute o script de build e push:**

    Você precisará de um Personal Access Token (PAT) do GitHub para autenticar no GHCR. Defina-o como uma variável de ambiente `CR_PAT` antes de executar o script:

    ```bash
    export CR_PAT=seu_github_personal_access_token
    ./build-and-push.sh
    ```

    Este script fará o seguinte:
    *   Realizará o login no GHCR usando seu PAT.
    *   Construirá as imagens `finlog-backend` e `finlog-frontend`.
    *   Tagueará as imagens com `latest` e com um timestamp (`YYYYMMDD-HHMMSS`).
    *   Fará o push de ambas as tags para o seu repositório GHCR.

    **Nota:** O script `build-and-push.sh` é para uso manual. Para automação, o pipeline do GitHub Actions (Seção 5) cuidará disso.

## 5. Deploy no Kubernetes

O deploy no Kubernetes será gerenciado via Kustomize e FluxCD.

### 5.1. Criação de Kubernetes Secrets

Crie os secrets necessários para o banco de dados e a API da OpenAI. Substitua `sua_chave_api_openai` e `sua_senha_db` pelos valores reais.

```bash
kubectl create secret generic ai-secret --from-literal=api-key=sua_chave_api_openai
kubectl create secret generic db-secret --from-literal=url=postgresql://user:sua_senha_db@postgres:5432/finlog
```

### 5.2. Estrutura Kustomize

O projeto utiliza Kustomize para gerenciar os manifests do Kubernetes, permitindo configurações específicas para diferentes ambientes (dev/prod).

*   **`k8s/base/`**: Contém os manifests base para `Deployment`, `Service`, `Ingress` e `PersistentVolumeClaim`.
    *   `deployment.yaml`: Define os Deployments para backend e frontend, e um StatefulSet para o PostgreSQL. Inclui health checks e montagem de volumes.
    *   `service.yaml`: Define os Services para backend, frontend e PostgreSQL.
    *   `ingress.yaml`: Configura o Ingress para `finlog.jaco.lab` usando o Traefik Ingress Controller.
    *   `persistence.yaml`: Define os PersistentVolumeClaims para o PostgreSQL (`local-path`) e para uploads (`synology-nfs`).
    *   `kustomization.yaml`: Agrupa os recursos base e define os nomes das imagens a serem substituídas pelo CI/CD.

*   **`k8s/overlays/dev/`**: Contém configurações específicas para o ambiente de desenvolvimento.
    *   `kustomization.yaml`: Referencia a base e aplica patches específicos para dev.
    *   `patch.yaml`: Exemplo de patch para adicionar uma variável de ambiente `DEBUG=true` ao backend.

*   **`k8s/overlays/prod/`**: Estrutura para o ambiente de produção (a ser configurada conforme sua necessidade).

### 5.3. Aplicação dos Manifests

Para aplicar os manifests no seu cluster (usando o overlay de desenvolvimento como exemplo):

```bash
kubectl apply -k k8s/overlays/dev
```

**Nota:** Se você estiver usando FluxCD, ele monitorará o repositório GitOps e aplicará essas mudanças automaticamente quando detectá-las.

### 5.4. Configuração do Ingress (DNS)

O Ingress está configurado para o hostname `finlog.jaco.lab`. Você precisará garantir que este hostname resolva para o IP do seu Traefik Ingress Controller. Isso pode ser feito de algumas maneiras:

*   **Servidor DNS Local:** Se você tiver um servidor DNS em seu homelab, adicione um registro `A` para `finlog.jaco.lab` apontando para o IP do seu Ingress Controller.
*   **Arquivo `/etc/hosts`:** Para testes rápidos em sua máquina local, adicione a seguinte linha ao seu arquivo `/etc/hosts` (substitua `IP_DO_INGRESS_CONTROLLER` pelo IP real do seu Traefik Ingress Controller):

    ```
    IP_DO_INGRESS_CONTROLLER finlog.jaco.lab
    ```

## 6. GitOps com FluxCD e GitHub Actions

O workflow de GitOps garante que seu cluster Kubernetes esteja sempre sincronizado com o estado definido no seu repositório Git.

### 6.1. Pipeline CI/CD (GitHub Actions)

O arquivo `.github/workflows/ci-cd.yml` define o pipeline de CI/CD. Ele é acionado em cada push para a branch `main` ou em pull requests.

**Etapas Principais:**

1.  **`build-and-push`:**
    *   Faz login no GHCR usando `GITHUB_TOKEN` (fornecido automaticamente pelo GitHub Actions).
    *   Constrói as imagens Docker para backend e frontend.
    *   Faz o push das imagens para `ghcr.io/jacoisrael2/finlog-backend` e `ghcr.io/jacoisrael2/finlog-frontend`, tagueando-as com `latest` e com o `SHA` do commit.

2.  **`update-gitops`:**
    *   **Importante:** Esta etapa só é executada após o sucesso do `build-and-push` e apenas para pushes na branch `main`.
    *   Faz checkout do repositório (requer `secrets.GITOPS_TOKEN` com permissões de escrita).
    *   Atualiza o `newTag` das imagens no arquivo `k8s/base/kustomization.yaml` para o `SHA` do commit atual.
    *   Comita e faz push dessa alteração de volta para o repositório.

### 6.2. Sincronização com FluxCD

Seu FluxCD, configurado para monitorar o repositório `https://github.com/jacoisrael2/finlog.git` (ou o repositório onde seus manifests estão), detectará a alteração no `k8s/base/kustomization.yaml` (a nova tag da imagem). Automaticamente, o FluxCD aplicará essa mudança no cluster, garantindo que a nova versão da sua aplicação seja implantada sem intervenção manual.

## 7. Verificação e Acesso à Aplicação

Após o deploy, você pode verificar o status da aplicação:

1.  **Verificar Pods:**

    ```bash
    kubectl get pods -l app=backend
    kubectl get pods -l app=frontend
    kubectl get pods -l app=postgres
    ```

    Todos os pods devem estar no status `Running`.

2.  **Verificar Services:**

    ```bash
    kubectl get svc backend frontend postgres
    ```

3.  **Verificar Ingress:**

    ```bash
    kubectl get ingress finlog-ingress
    ```

    Certifique-se de que o `HOSTS` esteja como `finlog.jaco.lab` e o `ADDRESS` seja o IP do seu Ingress Controller.

4.  **Acessar a Aplicação:**

    Abra seu navegador e acesse `http://finlog.jaco.lab` para ver o frontend. A API do backend estará disponível em `http://finlog.jaco.lab/api`.

## 8. Próximos Passos e Melhorias

*   **Ambiente de Produção:** Configure o overlay `k8s/overlays/prod/` com configurações específicas para produção (e.g., mais réplicas, limites de recursos, etc.).
*   **Sealed Secrets:** Implemente Sealed Secrets para gerenciar suas credenciais de forma mais segura no Git.
*   **Monitoramento:** Integre o FinLog com suas ferramentas de monitoramento existentes (Prometheus, Grafana) para coletar métricas da aplicação.
*   **Backup do Banco de Dados:** Implemente uma estratégia de backup para o PostgreSQL.
*   **Testes:** Adicione testes automatizados ao pipeline de CI/CD.

--- 

**Autor:** Manus AI
