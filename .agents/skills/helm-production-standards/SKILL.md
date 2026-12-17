---
name: helm-production-standards
description: >-
  Use this skill when authoring, modifying, or validating Helm v3 charts,
  values files, or Kubernetes templates in resilience-engine.
---

# Helm Production Standards

Applies to all Helm charts under `charts/` (or `helm/`).

## Chart Structure & Clean Templates (DRY + KISS)

- Standard layout: `Chart.yaml`, `values.yaml`, `values.schema.json`, `.helmignore`, and `templates/` (`_helpers.tpl`, `deployment.yaml`, `service.yaml`, `serviceaccount.yaml`, `networkpolicy.yaml`, `pdb.yaml`, `hpa.yaml`, `NOTES.txt`).
- Put shared naming, standard Kubernetes `app.kubernetes.io/*` labels, and selector labels in `templates/_helpers.tpl`—never copy-paste label blocks.
- Keep each template file focused on one resource kind (`<= 300` lines).

## Security & Reliability Guardrails (SAST)

Every workload template (`Deployment`, `StatefulSet`, `Job`) must include:

- **Pod & Container `securityContext`**:
  - `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true` (where applicable), `capabilities.drop: ["ALL"]`.
  - Never set `privileged: true`, `hostNetwork: true`, `hostPID: true`, or `runAsUser: 0`.
- **Resources & Probes**: Define `resources.requests` and `resources.limits`, plus `livenessProbe` and `readinessProbe`.
- **Secrets**: Never store real passwords, API keys, or tokens in `values.yaml`. Reference external secrets (`existingSecret`) or Secret Manager CSI / SealedSecrets.
- **Image Pinning**: Never use `:latest` in production values; default `pullPolicy: IfNotPresent` with explicit semver/digest tags.

## Verification Commands

```bash
helm lint --strict <chart_dir>
helm template release-check <chart_dir>
```
