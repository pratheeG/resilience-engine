---
name: sast-and-quality-gates
description: >-
  Use this skill to run SAST checks, measure function lines, parameter counts,
  cyclomatic complexity, nesting depth, and coding check counts across Python,
  React/TypeScript, and Helm before finalizing changes.
---

# SAST & Code-Quality Gates

Enforces measurable static analysis, complexity, and security standards across `resilience-engine`.

## Enforced Limits

See [thresholds.md](./references/thresholds.md) for the full rule matrix. Summary:

- **Function lines**: `<= 40` hard max (target `<= 30`)
- **Parameters**: `<= 4` hard max (target `<= 3`)
- **Cyclomatic complexity**: `<= 10` hard max (target `<= 8`)
- **Nesting depth**: `<= 4` hard max (target `<= 3`)
- **File length**: `<= 300` lines hard max (target `<= 250`)
- **Coding check / SAST findings**: `0` allowed

## Workflow

1. **Per-file automatic gate**: `.agents/hooks.json` runs `.agents/hooks/lint_gate.py` automatically after `write_file` / `edit_file`. Fix any reported violations immediately.
2. **Targeted AST & SAST metrics check**:
   ```bash
   python .agents/skills/sast-and-quality-gates/scripts/sast_metrics.py --path <file-or-dir>
   ```
   Pass `--json` for machine-readable counts (total findings, security findings, complexity violations, parameter violations, line-length violations).
3. **Full repository check** (before completing a feature or PR):
   ```bash
   python .agents/skills/sast-and-quality-gates/scripts/run_all_checks.py
   ```

## Validation

A check passes only when:
- Exit code is `0` for `sast_metrics.py` and `run_all_checks.py`.
- Coding check finding count is `0` across Ruff, Bandit, Mypy, ESLint (`--max-warnings 0`), `tsc --noEmit`, and `helm lint --strict`.
