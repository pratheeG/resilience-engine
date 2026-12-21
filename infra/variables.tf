variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GCP region for GKE Autopilot, Artifact Registry, and networking"
  type        = string
  default     = "asia-south1"
}

variable "environment" {
  description = "Environment label (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "cluster_name" {
  description = "GKE Autopilot cluster name"
  type        = string
  default     = "resilience-engine-gke"
}

variable "registry_id" {
  description = "Artifact Registry Docker repository ID"
  type        = string
  default     = "resilience-engine"
}

variable "github_repo" {
  description = "GitHub repository in owner/repo format for Workload Identity Federation"
  type        = string
}

variable "deletion_protection" {
  description = "Prevent accidental Terraform destruction of the GKE cluster"
  type        = bool
  default     = false
}

variable "agent_namespace" {
  description = "Kubernetes namespace hosting the resilience-agent workload"
  type        = string
  default     = "resilience-engine"
}

variable "agent_ksa_name" {
  description = "Kubernetes ServiceAccount name bound to the agent GCP service account"
  type        = string
  default     = "resilience-agent"
}

variable "terraform_sa_email" {
  description = "Optional Terraform SA email to bind to the environment GitHub WIF pool"
  type        = string
  default     = ""
}
