resource "google_container_cluster" "autopilot" {
  name                = var.cluster_name
  project             = var.project_id
  location            = var.region
  enable_autopilot    = true
  deletion_protection = var.deletion_protection

  network    = var.network_id
  subnetwork = var.subnetwork_id

  ip_allocation_policy {
    cluster_secondary_range_name  = var.pods_range_name
    services_secondary_range_name = var.services_range_name
  }

  release_channel {
    channel = "REGULAR"
  }

  private_cluster_config {
    enable_private_nodes    = true
    enable_private_endpoint = false
    master_ipv4_cidr_block  = "172.16.0.0/28"
  }

  cluster_autoscaling {
    auto_provisioning_defaults {
      service_account = var.gke_runtime_sa_email
    }
  }

  resource_labels = {
    environment = var.environment
    managed_by  = "terraform"
  }
}
