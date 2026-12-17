"""Run all available Python, React/TS, Helm, and AST SAST checks in resilience-engine."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SAST_SCRIPT = Path(__file__).resolve().parent / "sast_metrics.py"


def _run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)
    output = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode, output


def _find_tool(name: str, extra_dirs: list[Path]) -> str | None:
    for folder in extra_dirs:
        for suffix in (".exe", ".cmd", ""):
            candidate = folder / f"{name}{suffix}"
            if candidate.exists():
                return str(candidate)
    return shutil.which(name)


def _check_python() -> list[str]:
    failures: list[str] = []
    py_dirs = [p for p in (ROOT / "agent", ROOT / "src", ROOT / "tests") if p.exists()]
    if not py_dirs:
        print("Python: no target directories yet (skipping ruff/bandit/mypy).")
        return failures
    venv_bins = [ROOT / ".venv" / "Scripts", ROOT / ".venv" / "bin", ROOT / "agent" / ".venv" / "Scripts"]
    targets = [str(p) for p in py_dirs]
    checks = [
        ("ruff", ["check", *targets]),
        ("bandit", ["-r", *targets, "-c", str(ROOT / "pyproject.toml")]),
        ("mypy", targets),
    ]
    for tool, args in checks:
        exe = _find_tool(tool, venv_bins)
        if not exe:
            print(f"Python ({tool}): not installed in PATH or .venv (skipping).")
            continue
        code, out = _run([exe, *args], ROOT)
        print(f"Python ({tool}): {'PASS' if code == 0 else 'FAIL'}")
        if code != 0:
            failures.append(f"{tool}:\n{out}")
    return failures


def _check_frontend() -> list[str]:
    fe_dirs = [p for p in (ROOT / "frontend", ROOT / "app" / "frontend") if (p / "package.json").exists()]
    if not fe_dirs:
        print("React/TS: no frontend package.json present yet (skipping).")
        return []
    npx = shutil.which("npx")
    if not npx:
        return ["npx not found for frontend checks"]
    failures: list[str] = []
    for fe_dir in fe_dirs:
        for label, cmd in [("tsc", [npx, "tsc", "--noEmit"]), ("eslint", [npx, "eslint", ".", "--max-warnings", "0"])]:
            code, out = _run(cmd, fe_dir)
            print(f"Frontend ({fe_dir.name}/{label}): {'PASS' if code == 0 else 'FAIL'}")
            if code != 0:
                failures.append(f"{fe_dir.name}/{label}:\n{out}")
    return failures


def _check_helm() -> list[str]:
    helm = shutil.which("helm")
    charts = sorted({p.parent for p in ROOT.rglob("Chart.yaml") if ".git" not in p.parts})
    if not charts:
        print("Helm: no Chart.yaml found yet (skipping).")
        return []
    if not helm:
        return ["helm binary not found in PATH"]
    failures: list[str] = []
    for chart in charts:
        for label, args in [("helm lint", ["lint", "--strict", str(chart)]), ("helm template", ["template", "check", str(chart)])]:
            code, out = _run([helm, *args], ROOT)
            print(f"Helm ({label} {chart.name}): {'PASS' if code == 0 else 'FAIL'}")
            if code != 0:
                failures.append(f"{label} ({chart.name}):\n{out}")
    return failures


def main() -> int:
    failures: list[str] = []
    code, ast_out = _run([sys.executable, str(SAST_SCRIPT), "--path", str(ROOT)], ROOT)
    print(ast_out)
    if code != 0:
        failures.append(ast_out)
    failures.extend(_check_python())
    failures.extend(_check_frontend())
    failures.extend(_check_helm())
    if failures:
        print("\n--- FAILURES ---")
        for err in failures:
            print(err)
        return 1
    print("\nAll available SAST and lint checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
