# Antigravity Workspace Guide (`resilience-engine`)

This workspace uses Antigravity customizations under `.agents/` alongside [AGENTS.md](./AGENTS.md).

## Customization Layout

- **Engineering Rules**: [AGENTS.md](./AGENTS.md) (always-on clean code principles, SAST limits, and security rules).
- **Skills** (`.agents/skills/`):
  - `clean-code-principles` — SOLID, KISS, DRY, YAGNI review & refactoring patterns.
  - `sast-and-quality-gates` — AST/static metrics checker (`sast_metrics.py`) + repo-wide gate runner (`run_all_checks.py`).
  - `python-production-standards` — FastAPI + LangGraph + Ruff + Bandit + Mypy standards.
  - `react-typescript-standards` — React 18 + strict TypeScript + ESLint standards.
  - `helm-production-standards` — Helm v3 chart structure, securityContext, and `helm lint --strict`.
- **Lifecycle Hooks** (`.agents/hooks.json`):
  - `PostToolUse` (`write_file|edit_file`): automatically runs stack-appropriate linters (`ruff`/`bandit`/`mypy`, `eslint`/`tsc`, `helm lint --strict`) and `sast_metrics.py` on modified files.

## Operational Expectations

1. **Follow clean-code & SAST standards**: write code that satisfies [AGENTS.md](./AGENTS.md) (SOLID, KISS, DRY, YAGNI, SAST limits) from the start.
2. **Treat hook failures as blockers**: if the `PostToolUse` lint/SAST hook flags an issue, fix it before moving to the next file.
