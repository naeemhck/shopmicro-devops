pipeline {
    agent any
    environment {
        DOCKERHUB_USER = 'naeemhck'          // <-- change to your DockerHub username
        IMAGE_TAG      = "${env.BUILD_NUMBER}"
        KUBECONFIG     = '/home/ubuntu/.kube/config'
    }
    triggers { githubPush() }               // GitHub webhook trigger
    stages {

        stage('1. Code Fetch') {
            steps {
                checkout scm
                script {
                    echo "Repository : ${env.GIT_URL}"
                    echo "Branch     : ${env.GIT_BRANCH}"
                    echo "Commit     : ${env.GIT_COMMIT}"
                    sh 'git log -1 --oneline && git status'
                }
            }
        }

        stage('2. Code Build') {
            agent { docker { image 'python:3.12-slim'; args '-u root:root'; reuseNode true } }
            steps {
                sh '''
                  for svc in frontend product order; do
                    echo "== Building $svc =="
                    pip install -r services/$svc/requirements.txt
                    python -m py_compile services/$svc/app.py
                  done
                '''
            }
        }

        stage('3. Unit Testing') {
            agent { docker { image 'python:3.12-slim'; args '-u root:root'; reuseNode true } }
            steps {
                sh 'pip install flask requests pytest && python -m pytest tests/unit -v --junitxml=test-results.xml'
            }
            post { always { junit 'test-results.xml' } }
        }

        stage('4. Docker Image Creation') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh '''
                      echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                      for svc in frontend product order; do
                        docker build -t $DOCKERHUB_USER/shopmicro-$svc:$IMAGE_TAG -t $DOCKERHUB_USER/shopmicro-$svc:latest services/$svc
                        docker push $DOCKERHUB_USER/shopmicro-$svc:$IMAGE_TAG
                        docker push $DOCKERHUB_USER/shopmicro-$svc:latest
                      done
                    '''
                }
            }
        }

        stage('5. Functional Testing') {
            steps {
                sh '''
                  docker network create shopmicro-net || true
                  docker rm -f frontend-test order-test product-test selenium-test 2>/dev/null || true
                  docker run -d --name product-test --network shopmicro-net $DOCKERHUB_USER/shopmicro-product:$IMAGE_TAG
                  docker run -d --name order-test --network shopmicro-net -e PRODUCT_URL=http://product-test:5001 -e DB_PATH=/tmp/orders.db $DOCKERHUB_USER/shopmicro-order:$IMAGE_TAG
                  docker run -d --name frontend-test --network shopmicro-net -p 5000:5000 -e PRODUCT_URL=http://product-test:5001 -e ORDER_URL=http://order-test:5002 $DOCKERHUB_USER/shopmicro-frontend:$IMAGE_TAG
                  docker run -d --name selenium-test --network shopmicro-net -p 4444:4444 --shm-size=2g selenium/standalone-chrome:latest
                  for i in $(seq 1 30); do curl -sf http://localhost:5000/health && break || sleep 2; done
                  for i in $(seq 1 30); do curl -sf http://localhost:4444/wd/hub/status && break || sleep 2; done
                  python3 -m venv .venv-functional
                  .venv-functional/bin/pip install selenium pytest
                  BASE_URL=http://frontend-test:5000 SELENIUM_REMOTE_URL=http://localhost:4444/wd/hub \
                    .venv-functional/bin/python -m pytest tests/functional -v --junitxml=functional-results.xml
                '''
            }
            post {
                always {
                    junit 'functional-results.xml'
                    archiveArtifacts artifacts: 'screenshots/*.png', allowEmptyArchive: true
                    sh 'docker rm -f frontend-test order-test product-test selenium-test || true; docker network rm shopmicro-net || true'
                }
            }
        }

        stage('6. Kubernetes Deployment') {
            steps {
                sh '''
                  kubectl apply -f k8s/namespace.yaml
                  kubectl apply -f k8s/database.yaml
                  kubectl apply -f k8s/product.yaml
                  kubectl apply -f k8s/order.yaml
                  kubectl apply -f k8s/frontend.yaml
                  kubectl apply -f k8s/hpa.yaml
                  kubectl set image deployment/frontend-service frontend-service=$DOCKERHUB_USER/shopmicro-frontend:$IMAGE_TAG -n shopmicro
                  kubectl set image deployment/product-service product-service=$DOCKERHUB_USER/shopmicro-product:$IMAGE_TAG -n shopmicro
                  kubectl set image deployment/order-service order-service=$DOCKERHUB_USER/shopmicro-order:$IMAGE_TAG -n shopmicro
                  kubectl rollout status deployment/frontend-service -n shopmicro --timeout=180s
                  kubectl rollout status deployment/product-service -n shopmicro --timeout=180s
                  kubectl rollout status deployment/order-service -n shopmicro --timeout=180s
                  kubectl get pods,svc,hpa,pv,pvc -n shopmicro
                  kubectl describe hpa frontend-hpa -n shopmicro
                '''
            }
        }

        stage('7. Prometheus and Grafana') {
            steps {
                sh '''
                  kubectl apply -f monitoring/kube-state-metrics.yaml
                  kubectl apply -f monitoring/prometheus-k8s.yaml
                  kubectl rollout status deployment/prometheus -n shopmicro --timeout=120s
                  kubectl rollout status deployment/grafana -n shopmicro --timeout=120s
                  kubectl get pods,svc -n shopmicro
                  echo "Grafana: http://<minikube-ip>:30300  Prometheus: http://<minikube-ip>:30090"
                '''
            }
        }

        stage('8. Cleanup') {
            steps {
                input message: 'Verify application and monitoring, then proceed to cleanup?', ok: 'Cleanup'
                sh '''
                  kubectl delete -f monitoring/prometheus-k8s.yaml -f monitoring/kube-state-metrics.yaml --ignore-not-found
                  kubectl delete -f k8s/hpa.yaml -f k8s/frontend.yaml -f k8s/order.yaml -f k8s/product.yaml -f k8s/database.yaml --ignore-not-found
                  kubectl delete namespace shopmicro --ignore-not-found
                  docker rm -f $(docker ps -aq --filter name=shopmicro) 2>/dev/null || true
                  docker rmi $DOCKERHUB_USER/shopmicro-frontend:latest $DOCKERHUB_USER/shopmicro-frontend:$IMAGE_TAG \
                             $DOCKERHUB_USER/shopmicro-product:latest $DOCKERHUB_USER/shopmicro-product:$IMAGE_TAG \
                             $DOCKERHUB_USER/shopmicro-order:latest $DOCKERHUB_USER/shopmicro-order:$IMAGE_TAG || true
                  docker image prune -f
                  docker logout || true
                '''
            }
        }
    }
    post {
        failure { echo 'Pipeline FAILED - subsequent stages were not executed.' }
        success { echo 'Pipeline completed successfully.' }
    }
}
