# LitmusChaos Chart Values (`charts/litmus/`)

Configuration values passed to the upstream `litmuschaos/litmus` Helm chart during deployment (migrated from `chaos_engineering/k8s/litmus/deploy-litmus.ps1`).

## Key Differences from Local Minikube (`chaos_engineering`)

1. **Service Type**: Uses `LoadBalancer` instead of `NodePort` so Chaos Center gets a GKE External IP without `minikube tunnel`.
2. **Namespace & RBAC**: Deployed into its own `litmus` namespace, while [charts/app/templates/litmus/rbac.yaml](../app/templates/litmus/rbac.yaml) and [cluster-rbac.yaml](../app/templates/litmus/cluster-rbac.yaml) automatically grant `litmus` and `litmus-admin` ServiceAccounts access to the target app namespace.
3. **GKE Autopilot Note**: API-driven experiments (`pod-delete`) work on Autopilot; host/runtime-socket experiments (`pod-cpu-hog`, `pod-memory-hog`, `pod-network-loss`) require GKE Standard (`COS_CONTAINERD`, `/run/containerd/containerd.sock`) because Autopilot blocks privileged containers.
