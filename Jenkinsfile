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
        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    minikube image load fraud-detection-api:v1
                    kubectl apply -f k8s/fraud-deployment.yaml
                    kubectl rollout status deployment/fraud-api-deployment --timeout=120s
                '''
            }
        }
    }
}
