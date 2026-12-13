terraform {
  required_version = ">= 1.5.0"
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

resource "local_file" "mlops_stack_manifest" {
  filename = "${path.module}/../k8s/terraform-applied-state.txt"
  content  = <<-EOT
    Project: Real-Time Fraud Detection System (MLOps)
    Cluster: minikube
    Service: fraud-api-service (NodePort :8000)
    Replicas: 2
  EOT
}
