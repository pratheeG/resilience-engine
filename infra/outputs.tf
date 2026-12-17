output "cluster_name" {
  description = "GKE Autopilot cluster name"
  value       = module.gke.cluster_name
}

output "cluster_location" {
  description = "GKE Autopilot cluster region"
  value       = module.gke.cluster_location
}

output "artifact_registry_url" {
  description = "Full Artifact Registry Docker repository URL"
  value       = module.registry.repository_url
}

output "app_static_ip" {
  description = "Static external IP reserved for the app LoadBalancer service"
  value       = module.network.app_static_ip
}

output "github_wif_provider" {
  description = "Workload Identity Provider resource name for GitHub Actions"
  value       = module.iam.github_wif_provider
}

output "github_deployer_sa" {
  description = "Service account email used by GitHub Actions"
  value       = module.iam.github_deployer_sa_email
}
