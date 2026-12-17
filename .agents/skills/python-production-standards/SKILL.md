---
name: python-production-standards
description: >-
  Use this skill when writing or reviewing Python code (FastAPI, LangGraph,
  Pydantic, Kubernetes/Prometheus clients, pytest) in resilience-engine.
---

# Python Production Standards

Applies to all Python modules (`agent/`, scripts, and tests).

## Architecture & Patterns

- **Package imports**: No `sys.path.insert` hacks; organize code as an installable package (`pyproject.toml`).
- **FastAPI lifespan & DI**: Build the LangGraph graph, HTTP clients, and Kubernetes/Prometheus clients inside `lifespan`, not at import time. Inject dependencies via `Depends()`.
- **Settings & Secrets**: Use `pydantic-settings` `BaseSettings` with `SecretStr` for tokens/API keys. Never log secrets or use `print()` (Ruff `T20` fails on `print`).
- **Protocols & Data Models**: Define `typing.Protocol` boundaries for `K8sClient`, `LitmusClient`, `PrometheusClient`, and LLM factories. Use Pydantic v2 models for API I/O and `TypedDict` / Pydantic for LangGraph state.
- **Error Handling**: Catch specific exceptions; never use bare `except:` or silent `except Exception: pass` (Bandit `S110`). Wrap external I/O with explicit timeouts (`httpx.Timeout`).

## SAST & Lint Commands

Run from repository root:

```bash
ruff check .
ruff format --check .
bandit -r agent -c pyproject.toml
mypy agent
pytest
python .agents/skills/sast-and-quality-gates/scripts/sast_metrics.py --path agent
```
