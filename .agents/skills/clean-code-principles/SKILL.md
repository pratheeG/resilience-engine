---
name: clean-code-principles
description: >-
  Use this skill when designing, writing, reviewing, or refactoring Python,
  React/TypeScript, or Helm code in resilience-engine to enforce SOLID, KISS,
  DRY, and YAGNI principles.
---

# Clean Code Principles (SOLID, KISS, DRY, YAGNI)

Apply these rules before writing new modules and during every refactor or migration from `chaos_engineering`.

## 1. SOLID in This Stack

| Principle | Python (FastAPI / LangGraph) | React + TypeScript | Helm Charts |
| :--- | :--- | :--- | :--- |
| **SRP** | Separate API routers, LangGraph nodes, domain services, and external clients (`k8s`, `litmus`, `prometheus`). | Separate data-fetching/hooks from presentational JSX components and API client functions. | One resource kind per template file (`deployment.yaml`, `service.yaml`, `networkpolicy.yaml`). |
| **OCP** | Register new faults/providers via registries (`fault_registry.json`, provider factory maps) instead of `if/elif` chains. | Parameterize components via props/composition (`children`, render slots) instead of mode flags. | Parameterize workloads via `values.yaml` & named templates rather than duplicating chart templates. |
| **LSP** | All LLM/client implementations return the same typed domain models and raise domain-level exceptions. | Sub-components and custom hook adapters honor the same prop/return contracts. | Environment overlays (`values-prod.yaml`) must remain valid against `values.schema.json`. |
| **ISP** | Define narrow `typing.Protocol` interfaces per consumer (e.g., `MetricsReader` vs `ExperimentRunner`). | Pass only the fields a component renders—never pass an entire root state object when 2 fields suffice. | Keep helper partials small (`labels`, `selectorLabels`, `imageRef`). |
| **DIP** | Inject `Settings` and client protocols via FastAPI `Depends()` or factory constructors—never import-time globals. | Inject API clients/callbacks into hooks rather than hardcoding global Axios instances inside components. | Reference shared `_helpers.tpl` abstractions and external Secret names via values. |

## 2. KISS, DRY, YAGNI

- **KISS**: Prefer flat functions with early returns (`if not valid: return ...`) over nested `if/else` trees. Never exceed nesting depth `4` (target `<= 3`).
- **DRY**: If two blocks share non-trivial logic (retry loops, header builders, health-badge formatting, K8s label helpers), extract one parameterized helper. Do not duplicate error-handling boilerplate.
- **YAGNI**: Implement only what the current task or architecture requires. Do not add speculative abstract base classes, unused feature flags, or future-proofing shims.

## 3. Refactoring Checklist

1. Does every function have one clear responsibility and fit in `<= 30–40` lines?
2. Does any function take `> 4` parameters? If yes, bundle cohesive inputs into a Pydantic model, dataclass, or TypeScript `Props`/`Options` interface.
3. Are there repeated literals, `if/elif` type switches, or copy-pasted API calls? Replace with a table/mapping or shared helper.
4. Are dependencies injected cleanly so unit tests can mock them without monkeypatching module globals?
