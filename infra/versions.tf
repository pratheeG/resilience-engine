terraform {
  required_version = ">= 1.6.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }

  backend "gcs" {
    # Bucket name supplied via CI: terraform init -backend-config="bucket=<TF_STATE_BUCKET>"
    prefix = "resilience-engine/infra"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}
