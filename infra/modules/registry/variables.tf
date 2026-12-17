variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "Artifact Registry location"
  type        = string
}

variable "registry_id" {
  description = "Artifact Registry repository ID"
  type        = string
}

variable "environment" {
  description = "Environment label"
  type        = string
}

variable "gke_runtime_sa_email" {
  description = "GKE runtime service account email granted pull access"
  type        = string
}
