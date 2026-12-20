#!/bin/bash
# ShopMicro experiments for the report (run on the Minikube host).
# Usage: bash scripts/experiments.sh [scaling|fault|rolling|all]
set -u
NS=shopmicro
HOST="http://$(minikube ip):30080"

scaling() {
  echo "== HPA scaling: gradual Locust load 10 -> 50 -> 100 users =="
  kubectl get hpa,pods -n $NS
  (cd loadtest && bash load.sh "$HOST")
  kubectl get hpa,pods -n $NS
  kubectl describe hpa frontend-hpa -n $NS
}

fault() {
  echo "== Fault tolerance: delete a frontend pod, watch self-healing =="
  kubectl get pods -n $NS -l app=frontend-service
  kubectl delete pod -l app=frontend-service -n $NS --wait=false
  kubectl get pods -n $NS -w &
  WATCH=$!; sleep 30; kill $WATCH 2>/dev/null
  curl -s "$HOST/health"; echo
}

rolling() {
  echo "== Rolling update: deploy a new image tag with zero downtime =="
  TAG=${TAG:-latest}
  kubectl set image deployment/frontend-service \
    frontend-service=naeemhck/shopmicro-frontend:$TAG -n $NS
  kubectl rollout status deployment/frontend-service -n $NS
  kubectl rollout history deployment/frontend-service -n $NS
  curl -s "$HOST/health"; echo
}

case "${1:-all}" in
  scaling) scaling ;;
  fault) fault ;;
  rolling) rolling ;;
  all) scaling; fault; rolling ;;
  *) echo "usage: $0 [scaling|fault|rolling|all]"; exit 1 ;;
esac
