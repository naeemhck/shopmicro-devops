#!/bin/bash
# Gradual load for HPA demo: 10 -> 50 -> 100 concurrent users
HOST=${1:-http://localhost:30080}
for users in 10 50 100; do
  echo "=== $users users ==="
  locust -f locustfile.py --headless -u $users -r 10 -t 2m --host $HOST
  kubectl get hpa,pods -n shopmicro
done
