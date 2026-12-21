locals {
  required_apis = toset([
    "container.googleapis.com",
    "artifactregistry.googleapis.com",
    "compute.googleapis.com",
    "iam.googleapis.com",
    "iamcredentials.googleapis.com",
    "cloudresourcemanager.googleapis.com",
    "aiplatform.googleapis.com",
  ])
}

resource "google_project_service" "apis" {
  for_each           = local.required_apis
  project            = var.project_id
  service            = each.value
  disable_on_destroy = false
}

module "iam" {
  source             = "./modules/iam"
  project_id         = var.project_id
  environment        = var.environment
  github_repo        = var.github_repo
  agent_namespace    = var.agent_namespace
  agent_ksa_name     = var.agent_ksa_name
  terraform_sa_email = var.terraform_sa_email

  depends_on = [google_project_service.apis]
}

module "network" {
  source      = "./modules/network"
  project_id  = var.project_id
  region      = var.region
  environment = var.environment

  depends_on = [google_project_service.apis]
}

module "registry" {
  source               = "./modules/registry"
  project_id           = var.project_id
  region               = var.region
  registry_id          = var.registry_id
  environment          = var.environment
  gke_runtime_sa_email = module.iam.gke_runtime_sa_email

  depends_on = [google_project_service.apis]
}

module "gke" {
  source               = "./modules/gke"
  project_id           = var.project_id
  region               = var.region
  cluster_name         = var.cluster_name
  environment          = var.environment
  network_id           = module.network.vpc_id
  subnetwork_id        = module.network.subnet_id
  pods_range_name      = module.network.pods_range_name
  services_range_name  = module.network.services_range_name
  gke_runtime_sa_email = module.iam.gke_runtime_sa_email
  deletion_protection  = var.deletion_protection

  depends_on = [google_project_service.apis, module.network, module.iam]
}

resource "google_service_account_iam_member" "agent_workload_wi" {
  service_account_id = module.iam.agent_workload_sa_name
  role               = "roles/iam.workloadIdentityUser"
  member             = "serviceAccount:${var.project_id}.svc.id.goog[${var.agent_namespace}/${var.agent_ksa_name}]"

  depends_on = [module.gke]
}
