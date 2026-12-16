pipeline {
    agent any

    environment {
        KUBECONFIG = '/home/abdullah/.kube/config'
        MINIKUBE_HOME = '/home/abdullah/.minikube'
    }

    stages {
        stage('Checkout & Validate') {
            steps {
                sh 'ls -la app.py train.py Dockerfile k8s/fraud-deployment.yaml infra/main.tf'
            }
        }
        stage('Build Docker Image') {
            steps {
                sh 'docker build -t fraud-detection-api:v1 .'
            }
        }
        stage('Test') {
            steps {
                sh """
                    set -e
                    trap 'docker rm -f fraud-api-test >/dev/null 2>&1 || true' EXIT
                    python3 -m py_compile app.py train.py
                    docker rm -f fraud-api-test >/dev/null 2>&1 || true
                    docker run -d --name fraud-api-test -p 18000:8000 fraud-detection-api:v1
                    for i in $(seq 1 15); do
                        if curl -sf http://localhost:18000/health >/dev/null || curl -sf http://localhost:18000/docs >/dev/null; then
                            echo "API test passed"
                            exit 0
                        fi
                        sleep 2
                    done
                    docker logs fraud-api-test || true
                    exit 1
                """
            }
        }
        stage('Deploy to Kubernetes') {
            steps {
                sh """
                    minikube image load fraud-detection-api:v1
                    kubectl apply -f k8s/fraud-deployment.yaml
                    kubectl rollout status deployment/fraud-api-deployment --timeout=120s
                """
            }
        }
    }
}
