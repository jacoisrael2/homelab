#!/usr/bin/env bash
# CNI + kube-proxy replacement. Talos exposes the API locally through KubePrism (localhost:7445).
set -euo pipefail
helm repo add cilium https://helm.cilium.io/ >/dev/null && helm repo update cilium >/dev/null
helm upgrade --install cilium cilium/cilium --version 1.20.5 -n kube-system \
  --set ipam.mode=kubernetes --set kubeProxyReplacement=true \
  --set securityContext.capabilities.ciliumAgent="{CHOWN,KILL,NET_ADMIN,NET_RAW,IPC_LOCK,SYS_ADMIN,SYS_RESOURCE,DAC_OVERRIDE,FOWNER,SETGID,SETUID}" \
  --set securityContext.capabilities.cleanCiliumState="{NET_ADMIN,SYS_ADMIN,SYS_RESOURCE}" \
  --set cgroup.autoMount.enabled=false --set cgroup.hostRoot=/sys/fs/cgroup \
  --set k8sServiceHost=localhost --set k8sServicePort=7445
