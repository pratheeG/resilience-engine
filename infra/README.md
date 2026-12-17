# Infrastructure (`infra/`)

Terraform modules provisioning GCP infrastructure in `asia-south1` for `resilience-engine`:

- **`modules/network/`**: VPC, GKE pod/service secondary ranges, Cloud Router + Cloud NAT, and a regional static external IP (`app_static_ip`).
- **`modules/registry/`**: Google Artifact Registry Docker repository (`asia-south1-docker.pkg.dev/<project>/resilience-engine`) with cleanup policies.
- **`modules/gke/`**: GKE Autopilot cluster (`enable_autopilot = true`) with private nodes and Workload Identity.
- **`modules/iam/`**: Least-privilege GKE runtime SA and GitHub Actions OIDC Workload Identity Federation (`github_deployer`).

## GitHub Variables & Secrets Required

| Kind | Name | Purpose |
| :--- | :--- | :--- |
| Variable | `GCP_PROJECT_ID` | Target GCP project ID |
| Variable | `TF_STATE_BUCKET` | Pre-created GCS bucket for Terraform remote state |
| Variable | `APP_STATIC_IP` | Output `app_static_ip` from `terraform output` (optional; if unset, GKE auto-assigns an External IP) |
| Secret | `GCP_WIF_PROVIDER` | Workload Identity Provider resource name (`projects/.../providers/...`) |
| Secret | `GCP_TERRAFORM_SA` | Bootstrap Terraform SA with permissions to create VPC/GKE/Registry/IAM |
| Secret | `GCP_DEPLOYER_SA` | Output `github_deployer_sa` used by `.github/workflows/deploy.yml` |
| Secret | `MONGODB_URI` | Full MongoDB connection URI injected into the Kubernetes Secret during Helm deploy |
