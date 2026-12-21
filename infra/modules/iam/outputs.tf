output "gke_runtime_sa_email" {
  value = google_service_account.gke_runtime.email
}

output "github_wif_provider" {
  value = google_iam_workload_identity_pool_provider.github.name
}

output "github_deployer_sa_email" {
  value = google_service_account.github_deployer.email
}

output "agent_workload_sa_email" {
  value = google_service_account.agent_workload.email
}

output "agent_workload_sa_name" {
  value = google_service_account.agent_workload.name
}
