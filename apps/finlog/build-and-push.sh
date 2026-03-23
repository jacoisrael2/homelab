#!/bin/bash

# Configurações
GH_USER="jacoisrael2"
BACKEND_IMAGE="ghcr.io/$GH_USER/finlog-backend"
FRONTEND_IMAGE="ghcr.io/$GH_USER/finlog-frontend"
TAG=$(date +%Y%m%d-%H%M%S)

echo "🚀 Iniciando build das imagens para FinLog..."

# Login no GHCR (será solicitado se não estiver logado)
echo "🔑 Fazendo login no GitHub Container Registry..."
echo $CR_PAT | docker login ghcr.io -u $GH_USER --password-stdin

# Build e Push Backend
echo "📦 Building Backend..."
docker build -t $BACKEND_IMAGE:latest -t $BACKEND_IMAGE:$TAG ./backend
docker push $BACKEND_IMAGE:latest
docker push $BACKEND_IMAGE:$TAG

# Build e Push Frontend
echo "📦 Building Frontend..."
docker build -t $FRONTEND_IMAGE:latest -t $FRONTEND_IMAGE:$TAG ./frontend
docker push $FRONTEND_IMAGE:latest
docker push $FRONTEND_IMAGE:$TAG

echo "✅ Build e Push finalizados com sucesso!"
echo "Nova tag gerada: $TAG"
echo "Agora atualize o kustomization.yaml com a nova tag ou deixe o FluxCD detectar o 'latest' (não recomendado para prod)."
