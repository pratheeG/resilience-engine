"""PostToolUse hook: runs Python, React+TypeScript, and Helm linters + SAST metrics."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

AGENTS_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = AGENTS_DIR.parent
SAST_SCRIPT = AGENTS_DIR / "skills" / "sast-and-quality-gates" / "scripts" / "sast_metrics.py"


def _run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)
    return proc.returncode, (proc.stdout + "\n" + proc.stderr).strip()


def _find_tool(name: str, extra_dirs: list[Path]) -> str | None:
    for folder in extra_dirs:
        for suffix in (".cmd", ".exe", ""):
            candidate = folder / f"{name}{suffix}"
            if candidate.exists():
                return str(candidate)
    return shutil.which(name)


def _find_upwards(start: Path, filename: str) -> Path | None:
    for parent in [start, *start.parents]:
        if (parent / filename).exists():
            return parent
        if parent == REPO_ROOT:
            break
    return None


def _check_python(file_path: Path) -> list[str]:
    errors: list[str] = []
    code, out = _run([sys.executable, str(SAST_SCRIPT), "--path", str(file_path)], REPO_ROOT)
    if code != 0:
        errors.append(out)
    venv_bins = [REPO_ROOT / ".venv" / "Scripts", REPO_ROOT / ".venv" / "bin", REPO_ROOT / "agent" / ".venv" / "Scripts"]
    tool_cmds = [
        ("ruff", ["check", str(file_path)]),
        ("bandit", ["-q", str(file_path)]),
        ("mypy", [str(file_path)]),
    ]
    for tool, args in tool_cmds:
        exe = _find_tool(tool, venv_bins)
        if not exe:
            continue
        rc, msg = _run([exe, *args], REPO_ROOT)
        if rc != 0:
            errors.append(f"[{tool}]\n{msg}")
    return errors


def _run_local_node_tool(pkg_root: Path, tool: str, args: list[str]) -> str | None:
    bin_dir = pkg_root / "node_modules" / ".bin"
    has_local = (bin_dir / f"{tool}.cmd").exists() or (bin_dir / tool).exists()
    exe = _find_tool(tool, [bin_dir]) if has_local else None
    if not exe:
        return None
    rc, msg = _run([exe, *args], pkg_root)
    return f"[{tool}]\n{msg}" if rc != 0 else None


def _check_ts(file_path: Path) -> list[str]:
    errors: list[str] = []
    if file_path.suffix.lower() in {".ts", ".tsx"}:
        code, out = _run([sys.executable, str(SAST_SCRIPT), "--path", str(file_path)], REPO_ROOT)
        if code != 0:
            errors.append(out)
    pkg_root = _find_upwards(file_path.parent, "package.json")
    if not pkg_root:
        return errors
    eslint_err = _run_local_node_tool(pkg_root, "eslint", ["--max-warnings", "0", str(file_path)])
    if eslint_err:
        errors.append(eslint_err)
    if (pkg_root / "tsconfig.json").exists():
        tsc_err = _run_local_node_tool(pkg_root, "tsc", ["--noEmit"])
        if tsc_err:
            errors.append(tsc_err)
    return errors


def _check_helm(file_path: Path) -> list[str]:
    chart_root = _find_upwards(file_path.parent, "Chart.yaml")
    if not chart_root:
        return []
    errors: list[str] = []
    code, out = _run([sys.executable, str(SAST_SCRIPT), "--path", str(file_path)], REPO_ROOT)
    if code != 0:
        errors.append(out)
    helm = shutil.which("helm")
    if not helm:
        return errors
    for label, args in [("helm lint", ["lint", "--strict", str(chart_root)]), ("helm template", ["template", "hook-check", str(chart_root)])]:
        rc, msg = _run([helm, *args], REPO_ROOT)
        if rc != 0:
            errors.append(f"[{label}]\n{msg}")
    return errors


def _extract_target(payload: dict[str, object]) -> Path | None:
    tool_call = payload.get("toolCall")
    if not isinstance(tool_call, dict):
        return None
    args = tool_call.get("args")
    if not isinstance(args, dict):
        return None
    raw = args.get("Path") or args.get("TargetFile") or args.get("path")
    if not isinstance(raw, str) or not raw:
        return None
    target = Path(raw).resolve()
    return target if target.exists() else None


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        target = _extract_target(payload)
        if not target or REPO_ROOT not in target.parents:
            print(json.dumps({}))
            return 0
        ext = target.suffix.lower()
        if ext == ".py":
            errors = _check_python(target)
        elif ext in {".ts", ".tsx", ".js", ".jsx"}:
            errors = _check_ts(target)
        elif ext in {".yaml", ".yml", ".tpl"}:
            errors = _check_helm(target)
        else:
            errors = []
        if errors:
            report = f"SAST / Lint gate failed for {target.name}:\n\n" + "\n\n".join(errors)
            print(json.dumps({"overwriteResult": report}))
        else:
            print(json.dumps({}))
    except Exception:
        print(json.dumps({}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
