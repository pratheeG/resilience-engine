variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GKE Autopilot region"
  type        = string
}

variable "cluster_name" {
  description = "GKE cluster name"
  type        = string
}

variable "environment" {
  description = "Environment label"
  type        = string
}

variable "network_id" {
  description = "VPC network self-link or ID"
  type        = string
}

variable "subnetwork_id" {
  description = "Subnet self-link or ID"
  type        = string
}

variable "pods_range_name" {
  description = "Secondary IP range name for pods"
  type        = string
}

variable "services_range_name" {
  description = "Secondary IP range name for services"
  type        = string
}

variable "gke_runtime_sa_email" {
  description = "Service account email used by Autopilot nodes"
  type        = string
}

variable "deletion_protection" {
  description = "Protect cluster from accidental deletion"
  type        = bool
}
