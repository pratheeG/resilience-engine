variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "environment" {
  description = "Environment label"
  type        = string
}

variable "github_repo" {
  description = "GitHub repository in owner/repo format"
  type        = string
}

variable "agent_namespace" {
  description = "Kubernetes namespace for the agent pod"
  type        = string
  default     = "resilience-engine"
}

variable "agent_ksa_name" {
  description = "Kubernetes ServiceAccount name for the agent pod"
  type        = string
  default     = "resilience-agent"
}

variable "terraform_sa_email" {
  description = "Optional Terraform SA email to bind to the GitHub WIF pool"
  type        = string
  default     = ""
}
