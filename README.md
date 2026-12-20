# ShopMicro — DevOps Lab Project

Microservices application (frontend + product + order + PostgreSQL/SQLite database)
deployed with Jenkins CI/CD, Docker, Kubernetes (Minikube), Prometheus and Grafana.

## Architecture
- **frontend-service** (Flask, port 5000, NodePort 30080): web UI, calls product + order services.
- **product-service** (Flask, port 5001): product catalogue API.
- **order-service** (Flask, port 5002): creates orders, calls product-service, persists to database.
- **postgres** (port 5432): database server on a PersistentVolume/PersistentVolumeClaim.
- Every service exposes `/health` and Prometheus `/metrics`.

## Run locally (no Docker)
```bash
python -m venv .venv && .venv/bin/pip install flask requests pytest
.venv/bin/python -m pytest tests/unit -v
DB_PATH=/tmp/orders.db .venv/bin/python services/product/app.py &
PRODUCT_URL=http://127.0.0.1:5001 DB_PATH=/tmp/orders.db PORT=5002 .venv/bin/python services/order/app.py &
PRODUCT_URL=http://127.0.0.1:5001 ORDER_URL=http://127.0.0.1:5002 PORT=5000 .venv/bin/python services/frontend/app.py &
curl http://127.0.0.1:5000/api/products
```

## Full setup on AWS EC2 (Jenkins + Docker + Minikube)
1. Launch Ubuntu 22.04 EC2 (t3.large or bigger, 30 GB disk). Open ports 22, 8080 (Jenkins), 30080, 30090, 30300 in the security group.
2. Install Docker, Jenkins, kubectl, Minikube:
```bash
sudo apt update && sudo apt install -y docker.io openjdk-17-jre-headless
sudo usermod -aG docker ubuntu && sudo usermod -aG docker jenkins
# Jenkins (official repo)
curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2023.key | sudo tee /usr/share/keyrings/jenkins-keyring.asc
echo "deb [signed-by=/usr/share/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" | sudo tee /etc/apt/sources.list.d/jenkins.list
sudo apt update && sudo apt install -y jenkins && sudo systemctl enable --now jenkins
# kubectl + minikube
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install kubectl /usr/local/bin/
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
minikube start --driver=docker --cpus=2 --memory=4096
minikube addons enable metrics-server
```
3. Push this folder to a new GitHub repository (e.g. `naeemhck/shopmicro-devops`).
4. Jenkins: install plugins **Git, Pipeline, Docker Pipeline, GitHub, JUnit**. Add DockerHub credentials with ID `dockerhub-creds`. Create a Pipeline job "shopmicro" → Pipeline script from SCM → your GitHub repo → branch `main`. Enable "GitHub hook trigger for GITScm polling".
5. GitHub repo → Settings → Webhooks → Add webhook: Payload URL `http://<EC2-public-IP>:8080/github-webhook/`, content type `application/json`, event: push.
6. Change `DOCKERHUB_USER` in the Jenkinsfile and image names in `k8s/*.yaml` to your DockerHub username.
7. Push any commit → pipeline runs all 8 stages. Stage 5 runs Selenium inside a `selenium/standalone-chrome` container on the test network (no Chrome needed on the Jenkins agent) and archives failure screenshots. Stage 6 deploys the exact build-number image tags pushed in Stage 4. Stage 8 (Cleanup) waits for your manual approval so you can verify and take screenshots first, then deletes monitoring, app resources, PV/PVC, namespace, containers and local images (latest + build tag).

## Manual Kubernetes deploy (without Jenkins)
```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/database.yaml -f k8s/product.yaml -f k8s/order.yaml -f k8s/frontend.yaml -f k8s/hpa.yaml
kubectl apply -f monitoring/kube-state-metrics.yaml -f monitoring/prometheus-k8s.yaml
kubectl get pods,svc,hpa -n shopmicro
minikube service frontend-service -n shopmicro --url
```

## Experiments for the report
- **Scaling:** `cd loadtest && bash load.sh http://$(minikube ip):30080` then `kubectl get hpa,pods -n shopmicro -w`
- **Fault recovery:** `kubectl delete pod -l app=frontend-service -n shopmicro` then `kubectl get pods -n shopmicro -w`
- **Rolling update:** change image tag / `kubectl set image deployment/frontend-service frontend-service=naeemhck/shopmicro-frontend:2 -n shopmicro` then `kubectl rollout status deployment/frontend-service -n shopmicro`
- **Grafana:** `http://$(minikube ip):30300` (admin / admin123). Prometheus data source and the ShopMicro dashboard are auto-provisioned from ConfigMaps (source: `monitoring/grafana-dashboard.json`); kube-state-metrics supplies replica/restart metrics and Prometheus scrapes cAdvisor for pod CPU/memory.
- **All experiments:** `bash scripts/experiments.sh all` (scaling, fault recovery, rolling update).

## Screenshots to capture
Jenkins stage view (all 8 stages green), unit test results page, DockerHub repositories,
Selenium test report, `kubectl get pods,svc,hpa`, HPA scaling under load, pod recovery,
rolling update, Prometheus targets page, Grafana dashboard under load.
