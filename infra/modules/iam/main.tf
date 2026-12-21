locals {
  gke_runtime_roles = toset([
    "roles/logging.logWriter",
    "roles/monitoring.metricWriter",
    "roles/monitoring.viewer",
    "roles/artifactregistry.reader",
  ])

  github_deployer_roles = toset([
    "roles/artifactregistry.repoAdmin",
    "roles/container.developer",
  ])

  agent_workload_roles = toset([
    "roles/aiplatform.user",
    "roles/logging.logWriter",
    "roles/monitoring.metricWriter",
  ])
}

resource "google_service_account" "gke_runtime" {
  account_id   = "resilience-${var.environment}-gke-node"
  display_name = "GKE Autopilot Runtime SA (${var.environment})"
  project      = var.project_id
}

resource "google_project_iam_member" "gke_runtime" {
  for_each = local.gke_runtime_roles
  project  = var.project_id
  role     = each.value
  member   = "serviceAccount:${google_service_account.gke_runtime.email}"
}

resource "google_iam_workload_identity_pool" "github" {
  project                   = var.project_id
  workload_identity_pool_id = "github-actions-${var.environment}"
  display_name              = "GitHub Actions Pool"
}

resource "google_iam_workload_identity_pool_provider" "github" {
  project                            = var.project_id
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github-oidc"
  display_name                       = "GitHub OIDC Provider"

  attribute_mapping = {
    "google.subject"       = "assertion.sub"
    "attribute.actor"      = "assertion.actor"
    "attribute.repository" = "assertion.repository"
  }

  attribute_condition = "assertion.repository == '${var.github_repo}'"

  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account" "github_deployer" {
  account_id   = "resilience-${var.environment}-gh-deploy"
  display_name = "GitHub Actions Deployer SA (${var.environment})"
  project      = var.project_id
}

resource "google_project_iam_member" "github_deployer" {
  for_each = local.github_deployer_roles
  project  = var.project_id
  role     = each.value
  member   = "serviceAccount:${google_service_account.github_deployer.email}"
}

resource "google_service_account_iam_member" "github_wif_binding" {
  service_account_id = google_service_account.github_deployer.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository/${var.github_repo}"
}

resource "google_service_account_iam_member" "terraform_wif_binding" {
  count              = var.terraform_sa_email != "" ? 1 : 0
  service_account_id = "projects/${var.project_id}/serviceAccounts/${var.terraform_sa_email}"
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository/${var.github_repo}"
}

resource "google_service_account" "agent_workload" {
  account_id   = "resilience-${var.environment}-agent"
  display_name = "Resilience Agent Workload SA (${var.environment})"
  project      = var.project_id
}

resource "google_project_iam_member" "agent_workload" {
  for_each = local.agent_workload_roles
  project  = var.project_id
  role     = each.value
  member   = "serviceAccount:${google_service_account.agent_workload.email}"
}
