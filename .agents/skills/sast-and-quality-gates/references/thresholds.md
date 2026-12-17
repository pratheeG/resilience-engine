# SAST & Complexity Threshold Reference

## 1. Universal Complexity & Size Limits

| Metric | Target | Hard Fail | Why |
| :--- | :--- | :--- | :--- |
| Function / Method Lines | `<= 30` | `> 40` | Forces SRP and readable units |
| Parameters | `<= 3` | `> 4` | Prevents positional mistakes; encourages typed DTOs/Props |
| Cyclomatic Complexity | `<= 8` | `> 10` | Keeps branching paths testable |
| Nesting Depth | `<= 3` | `> 4` | Enforces guard clauses & early returns |
| Source File Lines | `<= 250` | `> 300` | Prevents god-modules and god-components |
| Coding Check Findings | `0` | `> 0` | Zero-warning policy |

## 2. Language-Specific SAST Rules

### Python
- **Ruff** (`pyproject.toml`): `E, W, F, I, B, S, C90, PL, UP, SIM, PT, ASYNC, RUF, T20`
  - `S`: Bandit security checks (`S105/S106` hardcoded passwords, `S301` pickle, `S307` eval, `S506` unsafe yaml, `S602` subprocess `shell=True`, `S110` try-except-pass).
  - `C901`: McCabe complexity `<= 10`.
  - `PLR0913`: Max args `<= 4`; `PLR0915`: Max statements `<= 40`; `PLR0912`: Max branches `<= 10`; `PLR0911`: Max returns `<= 4`.
  - `T20`: Disallow `print()`.
- **Bandit**: Deep AST security scan (`bandit -r`).
- **Mypy**: `--strict` type checking.

### React + TypeScript
- **ESLint** (`max-lines-per-function`, `max-params`, `complexity`, `max-depth`, `max-lines`, `@typescript-eslint/no-explicit-any`, `react-hooks/rules-of-hooks`, `react-hooks/exhaustive-deps`, `no-eval`, `no-implied-eval`).
- **TypeScript**: `tsc --noEmit` with `strict: true`.
- **AST Security Checks**: Flag `dangerouslySetInnerHTML`, `eval(`, `new Function(`, `: any`, hardcoded tokens/keys.

### Helm / Kubernetes
- **`helm lint --strict`**: Zero errors or warnings.
- **`helm template`**: Must render cleanly.
- **Container / Pod Security**: Flag `privileged: true`, `allowPrivilegeEscalation: true`, `runAsNonRoot: false`, `runAsUser: 0`, `hostNetwork: true`, `hostPID: true`, `hostPath`, missing `resources.limits`/`requests`, or hardcoded secrets.
