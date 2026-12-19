#!/usr/bin/env bash
# Platform layer after Cilium: local-path (default StorageClass), MetalLB (L2 pool) and Traefik (sole ingress).
set -euo pipefail
export KUBECONFIG=${KUBECONFIG:-$HOME/.kube/config}
HERE=$(cd "$(dirname "$0")" && pwd)
ns(){ kubectl create ns $1 --dry-run=client -o yaml | kubectl apply -f - >/dev/null; [ -z "${2:-}" ] || kubectl label ns $1 pod-security.kubernetes.io/enforce=privileged --overwrite >/dev/null; }
echo "== armazenamento"
curl -sSfL https://raw.githubusercontent.com/rancher/local-path-provisioner/v0.0.35/deploy/local-path-storage.yaml | sed 's#/opt/local-path-provisioner#/var/mnt/local-path#' | kubectl apply -f - >/dev/null   # Talos user volume path
kubectl label ns local-path-storage pod-security.kubernetes.io/enforce=privileged --overwrite
kubectl patch sc local-path -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"true"}}}'
echo "== metallb"
ns metallb-system priv
helm repo add metallb https://metallb.github.io/metallb >/dev/null; helm repo add traefik https://traefik.github.io/charts >/dev/null; helm repo update metallb traefik >/dev/null
helm upgrade --install metallb metallb/metallb -n metallb-system --version 0.16.2 --wait --timeout 6m >/dev/null
cat <<Y | kubectl apply -f -
apiVersion: metallb.io/v1beta1
kind: IPAddressPool
metadata: {name: lan, namespace: metallb-system}
spec: {addresses: [192.168.1.110-192.168.1.119]}
---
apiVersion: metallb.io/v1beta1
kind: L2Advertisement
metadata: {name: lan, namespace: metallb-system}
spec: {ipAddressPools: [lan]}
Y
echo "== traefik"
ns traefik
helm upgrade --install traefik traefik/traefik -n traefik --version 39.0.5 --set service.type=LoadBalancer --set-string 'service.annotations.metallb\.io/loadBalancerIPs=192.168.1.110' --set ports.web.nodePort=30922 --set ports.websecure.nodePort=30642 -f "$HERE/traefik-values.yaml" --wait --timeout 6m >/dev/null
kubectl get svc -n traefik; kubectl get sc
