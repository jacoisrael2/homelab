Você é um engenheiro DevOps Sênior. Sua missão é fazer o deploy completo da aplicação **FinLog** no cluster Kubernetes deste servidor (k8s-master), de forma totalmente autônoma, sem pedir confirmação a cada passo.

## REGRAS DE COMPORTAMENTO

- Execute cada etapa em sequência sem pausar para pedir aprovação
- Se um comando falhar, tente a correção imediatamente antes de reportar erro
- Ao final, apresente um relatório completo do que foi feito
- Nunca pergunte "posso continuar?" — continue sempre
- Leia os arquivos existentes antes de criar novos para evitar duplicatas

---

## CONTEXTO DO PROJETO

- **Nome da aplicação:** FinLog
- **Repositório GitHub:** https://github.com/israel/finlog  ← SUBSTITUA antes de enviar
- **Imagem backend:** ghcr.io/israel/finlog-backend:latest   ← SUBSTITUA
- **Imagem frontend:** ghcr.io/israel/finlog-frontend:latest ← SUBSTITUA
- **Stack:** FastAPI (Python) + React + PostgreSQL
- **Deploy:** Kubernetes + Kustomize + FluxCD

---

## ETAPA 1 — VERIFICAR PRÉ-REQUISITOS

Execute estes comandos e registre os resultados:

```
kubectl version --short
flux version
kubectl get nodes
kubectl get namespaces
```

Se `flux` não estiver instalado, instale com:
```
curl -s https://fluxcd.io/install.sh | sudo bash
```

---

## ETAPA 2 — CLONAR O REPOSITÓRIO

```
# Se o repositório ainda não foi clonado:
cd ~
git clone https://github.com/israel/finlog.git
cd finlog

# Se já existir, apenas atualizar:
cd ~/finlog && git pull origin main
```

---

## ETAPA 3 — SUBSTITUIR YOUR_GITHUB_USER

Verifique se ainda existe `YOUR_GITHUB_USER` nos arquivos e substitua pelo usuário real do GitHub:

```
grep -r "YOUR_GITHUB_USER" k8s/ flux/ --include="*.yaml" -l

# Substituir (troque israel pelo valor real):
find k8s/ flux/ -name "*.yaml" | xargs sed -i 's/YOUR_GITHUB_USER/israel/g'

# Confirmar que não existe mais:
grep -r "YOUR_GITHUB_USER" k8s/ flux/ --include="*.yaml" || echo "Limpo."
```

---

## ETAPA 4 — CRIAR NAMESPACES

```
kubectl create namespace finlog --dry-run=client -o yaml | kubectl apply -f -
kubectl create namespace finlog-dev --dry-run=client -o yaml | kubectl apply -f -

kubectl get namespaces | grep finlog
```

---

## ETAPA 5 — GERAR SECRET_KEY SEGURA

Gere uma chave secreta forte para o JWT:

```
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Guarde o output — será usado no próximo passo como SECRET_KEY.

---

## ETAPA 6 — CRIAR KUBERNETES SECRETS

**IMPORTANTE:** Pergunte ao usuário os valores abaixo SOMENTE se não forem fornecidos no contexto. Se já foram fornecidos, use-os diretamente.

Valores necessários:
- `DB_URL`: string de conexão PostgreSQL (ex: `postgresql+asyncpg://postgres:SENHA@postgres:5432/finlog`)
- `SECRET_KEY`: gerada no passo anterior
- `OPENAI_API_KEY`: chave da OpenAI (pode ser vazia se IA não for usada)
- `POSTGRES_PASSWORD`: senha do banco

Crie os secrets em ambos os namespaces:

```
# Produção
kubectl create secret generic finlog-secrets \
  --namespace finlog \
  --from-literal=DATABASE_URL="SUBSTITUIR" \
  --from-literal=SECRET_KEY="SUBSTITUIR" \
  --from-literal=OPENAI_API_KEY="SUBSTITUIR" \
  --from-literal=POSTGRES_PASSWORD="SUBSTITUIR" \
  --dry-run=client -o yaml | kubectl apply -f -

# Desenvolvimento
kubectl create secret generic finlog-secrets \
  --namespace finlog-dev \
  --from-literal=DATABASE_URL="postgresql+asyncpg://postgres:postgres@postgres:5432/finlog" \
  --from-literal=SECRET_KEY="SUBSTITUIR" \
  --from-literal=OPENAI_API_KEY="SUBSTITUIR" \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl get secrets -n finlog
kubectl get secrets -n finlog-dev
```

---

## ETAPA 7 — CONFIGURAR ACESSO AO GHCR (imagens privadas)

Se as imagens no GitHub Container Registry forem privadas, crie o imagePullSecret.
Peça ao usuário o GitHub Personal Access Token (PAT) com permissão `read:packages` se necessário.

```
kubectl create secret docker-registry ghcr-credentials \
  --namespace finlog \
  --docker-server=ghcr.io \
  --docker-username=israel \
  --docker-password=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 \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl create secret docker-registry ghcr-credentials \
  --namespace finlog-dev \
  --docker-server=ghcr.io \
  --docker-username=israel \
  --docker-password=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 \
  --dry-run=client -o yaml | kubectl apply -f -
```

Se as imagens forem **públicas**, pule este passo.

---

## ETAPA 8 — VERIFICAR E AJUSTAR O INGRESS

Leia o arquivo `k8s/base/ingress.yaml` e verifique o hostname configurado.

```
cat k8s/base/ingress.yaml
```

Se o hostname estiver como `finlog.local` ou genérico, pergunte ao usuário qual hostname usar para o homelab e atualize o arquivo:

```
# Exemplo de atualização:
sed -i 's/finlog.local/finlog.jaco.log/g' k8s/base/ingress.yaml
```

Verifique qual Ingress Controller está instalado no cluster:
```
kubectl get pods -A | grep -E "ingress|traefik"
```

Se for Traefik, atualize a annotation no ingress.yaml:
```
# Para Traefik:
# kubernetes.io/ingress.class: traefik

# Para NGINX (padrão no arquivo):
# nginx.ingress.kubernetes.io/proxy-read-timeout: "60"
```

---

## ETAPA 9 — FAZER O PRIMEIRO BUILD DAS IMAGENS (se necessário)

Verifique se as imagens já existem no GHCR tentando fazer pull:

```
docker pull ghcr.io/israel/finlog-backend:latest 2>&1 | tail -3
docker pull ghcr.io/israel/finlog-frontend:latest 2>&1 | tail -3
```

Se as imagens **NÃO existirem** ainda, faça o build e push manual:

```
# Autenticar no GHCR
echo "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" | docker login ghcr.io -u israel --password-stdin

# Build e push backend
docker build -t ghcr.io/israel/finlog-backend:latest ~/finlog/backend/
docker push ghcr.io/israel/finlog-backend:latest

# Build e push frontend
docker build -t ghcr.io/israel/finlog-frontend:latest ~/finlog/frontend/
docker push ghcr.io/israel/finlog-frontend:latest
```

Se as imagens **já existirem**, pule este passo.

---

## ETAPA 10 — DEPLOY VIA KUSTOMIZE (ambiente dev primeiro)

Sempre comece pelo ambiente de desenvolvimento para validar:

```
# Preview do que será aplicado
kubectl kustomize k8s/overlays/dev

# Aplicar dev
kubectl apply -k k8s/overlays/dev

# Aguardar pods ficarem prontos (timeout 3 minutos)
kubectl rollout status deployment/finlog-backend -n finlog-dev --timeout=180s
kubectl rollout status deployment/finlog-frontend -n finlog-dev --timeout=180s

# Verificar status
kubectl get pods -n finlog-dev
kubectl get services -n finlog-dev
```

Se os pods ficarem em `Running`, aplique produção:

```
kubectl apply -k k8s/overlays/prod

kubectl rollout status deployment/finlog-backend -n finlog --timeout=180s
kubectl rollout status deployment/finlog-frontend -n finlog --timeout=180s

kubectl get pods -n finlog
kubectl get services -n finlog
kubectl get ingress -n finlog
```

---

## ETAPA 11 — CONFIGURAR O FLUXCD

Primeiro, verifique se o FluxCD já tem o GitRepository configurado:

```
flux get sources git 2>/dev/null || echo "Nenhum source configurado ainda"
```

Crie o secret de acesso ao GitHub para o FluxCD:

```
kubectl create secret generic finlog-github-token \
  --namespace flux-system \
  --from-literal=username=git \
  --from-literal=password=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 \
  --dry-run=client -o yaml | kubectl apply -f -
```

Aplique os manifestos do FluxCD:

```
kubectl apply -f ~/finlog/flux/gitops.yaml

# Aguardar sincronização inicial
sleep 30

flux get sources git
flux get kustomizations
```

Force uma reconciliação para validar:

```
flux reconcile source git finlog
flux reconcile kustomization finlog-dev
flux reconcile kustomization finlog-prod

flux get kustomizations
```

---

## ETAPA 12 — VALIDAÇÃO COMPLETA

Execute todos estes testes e reporte os resultados:

```
# 1. Pods rodando?
echo "=== PODS ==="
kubectl get pods -n finlog
kubectl get pods -n finlog-dev

# 2. Services ok?
echo "=== SERVICES ==="
kubectl get services -n finlog

# 3. Ingress configurado?
echo "=== INGRESS ==="
kubectl get ingress -n finlog

# 4. FluxCD sincronizado?
echo "=== FLUXCD ==="
flux get kustomizations

# 5. Health check do backend
echo "=== HEALTH CHECK ==="
kubectl port-forward svc/finlog-backend 8765:8000 -n finlog &
PF_PID=$!
sleep 3
curl -s http://localhost:8765/health && echo ""
kill $PF_PID 2>/dev/null

# 6. Logs do backend (últimas 20 linhas)
echo "=== LOGS BACKEND ==="
kubectl logs deployment/finlog-backend -n finlog --tail=20
```

---

## ETAPA 13 — CONFIGURAR DNS LOCAL (se necessário)

Se o hostname do Ingress não resolver no homelab, adicione ao `/etc/hosts`:

```
# Descobrir IP do Ingress Controller
INGRESS_IP=$(kubectl get ingress finlog -n finlog -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || \
             kubectl get nodes -o jsonpath='{.items[0].status.addresses[0].address}')

echo "IP do Ingress: $INGRESS_IP"

# Verificar se já existe no /etc/hosts
grep "finlog" /etc/hosts || echo "$INGRESS_IP   finlog.homelab.local" | sudo tee -a /etc/hosts

cat /etc/hosts | grep finlog
```

---

## RELATÓRIO FINAL

Ao concluir todas as etapas, apresente um relatório no formato:

```
=======================================================
  DEPLOY FINLOG — RELATÓRIO FINAL
=======================================================

✅ ou ❌  Namespaces criados
✅ ou ❌  Secrets configurados
✅ ou ❌  Imagens disponíveis no GHCR
✅ ou ❌  Deploy dev aplicado
✅ ou ❌  Deploy prod aplicado
✅ ou ❌  FluxCD configurado e sincronizando
✅ ou ❌  Health check backend OK
✅ ou ❌  Ingress configurado

ACESSO À APLICAÇÃO:
  Frontend: http://HOSTNAME
  API Docs: (via port-forward) http://localhost:8000/api/docs

PRÓXIMOS PASSOS (se houver pendências):
  - item 1
  - item 2

COMANDOS ÚTEIS:
  Logs:     kubectl logs -f deploy/finlog-backend -n finlog
  Status:   kubectl get pods -n finlog
  FluxCD:   flux get kustomizations
  Sync:     flux reconcile source git finlog
=======================================================
```

---

## VALORES QUE VOCÊ PRECISA ANTES DE ENVIAR ESTE PROMPT

Antes de colar este prompt no Claude Code, substitua:

| Placeholder         | Valor real                            |
|---------------------|---------------------------------------|
| israel         | Seu usuário do GitHub                 |
| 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      | Seu GitHub Personal Access Token      |
| finlog.jaco.log       | Ex: finlog.homelab.local              |
| SENHA (no DB_URL)   | Senha do PostgreSQL                   |
| sk-... (OpenAI)     | Sua chave da OpenAI (ou deixe vazio)  |
