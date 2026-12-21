#!/usr/bin/env bash
set -uo pipefail
echo "=== NODES ==="
kubectl get nodes -o wide || true
echo "=== ARGOCD APPS ==="
kubectl -n argocd get applications -o wide || true
kubectl -n argocd describe applications || true
echo "=== PODS (ALL) ==="
kubectl get pods -A -o wide || true
echo "=== RECENT EVENTS ==="
kubectl get events -A --sort-by='.lastTimestamp' | tail -n 60 || true
echo "=== AIRQ-API LOGS ==="
kubectl -n apps logs -l app.kubernetes.io/name=airq-api --tail=100 || true
echo "=== ARGOCD REPO SERVER LOGS ==="
kubectl -n argocd logs -l app.kubernetes.io/name=argocd-repo-server --tail=50 || true
