# Resilience Engine — Engineering Constitution

`resilience-engine` is the production-grade evolution of `chaos_engineering`, built around a **Python** (LangGraph + FastAPI) AI orchestrator, **React + TypeScript** control plane, and **Helm** Kubernetes charts (with LitmusChaos and Prometheus/Grafana observability).

## 1. Clear Coding Principles

Every line of code and configuration in this repository must follow:

- **SOLID**:
  - **Single Responsibility (SRP)**: One module, class, React component/hook, or Helm template does one job. Separate HTTP/API transport, domain logic, LLM orchestration, and external clients (`k8s`, `litmus`, `prometheus`).
  - **Open/Closed (OCP)**: Extend behavior via registries, strategy/protocol interfaces, and data-driven templates (`fault_registry.json`, Jinja2/Helm values) rather than editing core control flow with `if/elif` chains.
  - **Liskov Substitution (LSP)**: Subtypes, LLM providers, and repository/client implementations must honor the base contract without raising unexpected types or requiring caller special-casing.
  - **Interface Segregation (ISP)**: Keep Python `Protocol`s, TypeScript interfaces, and React component props small and focused on what the consumer actually uses.
  - **Dependency Inversion (DIP)**: Depend on abstractions/protocols and inject settings, clients, and callbacks at startup—never instantiate global clients or mutate `sys.path` at import time.
- **KISS (Keep It Simple, Stupid)**: Prefer clear control flow, shallow nesting, and standard library primitives over clever metaprogramming or over-engineered abstractions.
- **DRY (Don't Repeat Yourself)**: Extract shared helpers, custom hooks, typed API wrappers, and Helm `_helpers.tpl` partials instead of duplicating logic across files.
- **YAGNI (You Aren't Gonna Need It)**: Do not build speculative features, unused config flags, dead fallback paths, or unrequested abstractions.

## 2. SAST & Code-Quality Thresholds

All code in `resilience-engine` is gated against these hard limits:

| Metric | Target | Hard Limit (Fail) | Scope |
| :--- | :--- | :--- | :--- |
| **Function / Method Lines** | `<= 30` | `> 40` | Python functions, TS/TSX functions & components |
| **Function Parameters** | `<= 3` | `> 4` | Use Pydantic models, dataclasses, or typed options/props objects |
| **Cyclomatic Complexity** | `<= 8` | `> 10` | Per function/method |
| **Nesting Depth** | `<= 3` | `> 4` | Enforce early returns / guard clauses |
| **File Length** | `<= 250` | `> 300` | Source files (`.py`, `.ts`, `.tsx`) |
| **Coding Check Findings** | `0` | `> 0` | Zero Ruff/Bandit/Mypy/ESLint/`tsc`/`helm lint` warnings or errors |

### Security & SAST Zero-Tolerance Rules

- **No hardcoded secrets**, tokens, passwords, or internal cluster credentials in code, `.env` examples, or `values.yaml`.
- **Python**: No `eval`/`exec`, `pickle`, `yaml.load` (use `yaml.safe_load`), `subprocess(..., shell=True)`, SQL/command string interpolation, or bare `except:`. Use structured logging (`logging` / `structlog`), never `print()` in production modules.
- **React / TypeScript**: Strict mode enabled (`strict: true`, no `any`, no `@ts-ignore` without justification), no `dangerouslySetInnerHTML`, sanitize/validate API payloads, abort/clean up effects.
- **Helm / Kubernetes**: `helm lint --strict` and `helm template` must pass with zero warnings. Containers must set `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, drop `ALL` capabilities, and define `resources.requests` + `resources.limits` and readiness/liveness probes.

## 3. Stack Tooling & Verification

- **Python**: `ruff check`, `ruff format --check`, `bandit -r`, `mypy`, `pytest`, plus `.agents/skills/sast-and-quality-gates/scripts/sast_metrics.py`.
- **React + TypeScript**: `npx tsc --noEmit`, `npx eslint . --max-warnings 0`, `npm test` / `npm run build`, plus `sast_metrics.py`.
- **Helm**: `helm lint --strict <chart>`, `helm template <release> <chart>`.

Never mark a task complete until the relevant linters, SAST checks, and tests pass after your final edit.
