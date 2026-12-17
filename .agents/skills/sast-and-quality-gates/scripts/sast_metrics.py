"""Zero-dependency SAST and code-quality metrics checker for Python, TS/TSX, and Helm."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build"}
MAX_FILE_LINES = 300
MAX_FUNC_LINES = 40
MAX_PARAMS = 4
MAX_COMPLEXITY = 10
MAX_NESTING = 4

TS_FUNC_RE = re.compile(
    r"(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\(([^)]*)\)"
    r"|(?:const|let)\s+(\w+)\s*=\s*(?:async\s*)?\(([^)]*)\)\s*(?::[^=]+)?=>"
)
BRANCH_NODES = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.With,
    ast.AsyncWith,
    ast.Assert,
    ast.IfExp,
)


@dataclass(frozen=True)
class Finding:
    """Single SAST or complexity violation."""

    file: str
    line: int
    rule: str
    category: str
    message: str


def _iter_source_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    files: list[Path] = []
    for item in target.rglob("*"):
        if item.is_file() and not any(part in SKIP_DIRS for part in item.parts):
            files.append(item)
    return sorted(files)


def _calc_complexity(node: ast.AST) -> int:
    score = 1
    for child in ast.walk(node):
        if isinstance(child, BRANCH_NODES):
            score += 1
        elif isinstance(child, ast.BoolOp):
            score += max(len(child.values) - 1, 1)
        elif isinstance(child, ast.comprehension):
            score += 1 + len(child.ifs)
    return score


def _calc_nesting(node: ast.AST, depth: int = 0) -> int:
    nested_types = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith)
    best = depth
    for child in ast.iter_child_nodes(node):
        next_depth = depth + 1 if isinstance(child, nested_types) else depth
        best = max(best, _calc_nesting(child, next_depth))
    return best


def _count_py_params(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    args = fn.args
    names = [a.arg for a in (*args.posonlyargs, *args.args, *args.kwonlyargs)]
    if names and names[0] in {"self", "cls"}:
        names = names[1:]
    extra = int(args.vararg is not None) + int(args.kwarg is not None)
    return len(names) + extra


def _check_py_function(path: str, fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[Finding]:
    findings: list[Finding] = []
    end_line = getattr(fn, "end_lineno", fn.lineno) or fn.lineno
    lines = end_line - fn.lineno + 1
    if lines > MAX_FUNC_LINES:
        findings.append(Finding(path, fn.lineno, "SAST-FUNC-LEN", "size", f"`{fn.name}` has {lines} lines (max {MAX_FUNC_LINES})"))
    params = _count_py_params(fn)
    if params > MAX_PARAMS:
        findings.append(Finding(path, fn.lineno, "SAST-PARAMS", "signature", f"`{fn.name}` has {params} params (max {MAX_PARAMS})"))
    complexity = _calc_complexity(fn)
    if complexity > MAX_COMPLEXITY:
        findings.append(Finding(path, fn.lineno, "SAST-CC", "complexity", f"`{fn.name}` complexity is {complexity} (max {MAX_COMPLEXITY})"))
    nesting = _calc_nesting(fn)
    if nesting > MAX_NESTING:
        findings.append(Finding(path, fn.lineno, "SAST-DEPTH", "complexity", f"`{fn.name}` nesting depth is {nesting} (max {MAX_NESTING})"))
    return findings


def _has_shell_true(call: ast.Call) -> bool:
    return any(
        kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True
        for kw in call.keywords
    )


def _check_py_security_node(path: str, node: ast.AST, is_prod: bool) -> list[Finding]:
    if isinstance(node, ast.ExceptHandler) and node.type is None:
        return [Finding(path, node.lineno, "SAST-PY-EXCEPT", "security", "Bare except clause is forbidden")]
    if not isinstance(node, ast.Call):
        return []
    findings: list[Finding] = []
    name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
    if name in {"eval", "exec"}:
        findings.append(Finding(path, node.lineno, "SAST-PY-EVAL", "security", f"Unsafe call `{name}()`"))
    if is_prod and name == "print":
        findings.append(Finding(path, node.lineno, "SAST-PY-PRINT", "quality", "Use structured logging instead of print()"))
    if _has_shell_true(node):
        findings.append(Finding(path, node.lineno, "SAST-PY-SHELL", "security", "subprocess shell=True is forbidden"))
    return findings


def _analyze_python(file_path: Path, text: str) -> list[Finding]:
    path_str = str(file_path)
    findings: list[Finding] = []
    total_lines = len(text.splitlines())
    if total_lines > MAX_FILE_LINES:
        findings.append(Finding(path_str, 1, "SAST-FILE-LEN", "size", f"File has {total_lines} lines (max {MAX_FILE_LINES})"))
    try:
        tree = ast.parse(text, filename=path_str)
    except SyntaxError as exc:
        return [Finding(path_str, exc.lineno or 1, "SAST-SYNTAX", "syntax", f"Python SyntaxError: {exc.msg}")]
    is_prod = ".agents" not in file_path.parts and "tests" not in file_path.parts
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            findings.extend(_check_py_function(path_str, node))
        findings.extend(_check_py_security_node(path_str, node, is_prod))
    return findings


def _count_brace_block(lines: list[str], start_idx: int) -> tuple[int, int]:
    depth = 0
    max_inner = 0
    started = False
    for idx in range(start_idx, len(lines)):
        opens = lines[idx].count("{")
        closes = lines[idx].count("}")
        if opens:
            started = True
        depth += opens
        max_inner = max(max_inner, depth - 1)
        depth -= closes
        if started and depth <= 0:
            return idx - start_idx + 1, max_inner
    return len(lines) - start_idx, max_inner


TS_LINE_RULES = (
    (r"dangerouslySetInnerHTML", "SAST-TS-XSS", "security", "Avoid dangerouslySetInnerHTML"),
    (r"\beval\s*\(|new\s+Function\s*\(", "SAST-TS-EVAL", "security", "Avoid eval/new Function"),
    (r":\s*any\b|\bas\s+any\b", "SAST-TS-ANY", "quality", "Avoid explicit `any` type"),
    (r"@ts-ignore", "SAST-TS-IGNORE", "quality", "Avoid @ts-ignore"),
)


def _check_ts_line_rules(path_str: str, lineno: int, line: str) -> list[Finding]:
    return [
        Finding(path_str, lineno, rule, cat, msg)
        for pattern, rule, cat, msg in TS_LINE_RULES
        if re.search(pattern, line)
    ]


def _parse_ts_signature(match: re.Match[str]) -> tuple[str, int]:
    fn_name = match.group(1) or match.group(3) or "anonymous"
    raw_params = (match.group(2) or match.group(4) or "").strip()
    if not raw_params:
        return fn_name, 0
    return fn_name, sum(1 for param in raw_params.split(",") if param.strip())


def _check_ts_function(path_str: str, lines: list[str], lineno: int, match: re.Match[str]) -> list[Finding]:
    findings: list[Finding] = []
    fn_name, param_count = _parse_ts_signature(match)
    if param_count > MAX_PARAMS:
        findings.append(Finding(path_str, lineno, "SAST-PARAMS", "signature", f"`{fn_name}` has {param_count} params (max {MAX_PARAMS})"))
    if "{" not in lines[lineno - 1]:
        return findings
    fn_lines, nesting = _count_brace_block(lines, lineno - 1)
    if fn_lines > MAX_FUNC_LINES:
        findings.append(Finding(path_str, lineno, "SAST-FUNC-LEN", "size", f"`{fn_name}` has {fn_lines} lines (max {MAX_FUNC_LINES})"))
    if nesting > MAX_NESTING:
        findings.append(Finding(path_str, lineno, "SAST-DEPTH", "complexity", f"`{fn_name}` nesting depth is {nesting} (max {MAX_NESTING})"))
    return findings


def _analyze_ts(file_path: Path, text: str) -> list[Finding]:
    path_str = str(file_path)
    lines = text.splitlines()
    findings: list[Finding] = []
    if len(lines) > MAX_FILE_LINES:
        findings.append(Finding(path_str, 1, "SAST-FILE-LEN", "size", f"File has {len(lines)} lines (max {MAX_FILE_LINES})"))
    for lineno, line in enumerate(lines, start=1):
        findings.extend(_check_ts_line_rules(path_str, lineno, line))
        match = TS_FUNC_RE.search(line)
        if match:
            findings.extend(_check_ts_function(path_str, lines, lineno, match))
    return findings


def _analyze_helm(file_path: Path, text: str) -> list[Finding]:
    path_str = str(file_path)
    lines = text.splitlines()
    findings: list[Finding] = []
    if len(lines) > MAX_FILE_LINES:
        findings.append(Finding(path_str, 1, "SAST-FILE-LEN", "size", f"Template has {len(lines)} lines (max {MAX_FILE_LINES})"))
    helm_rules = [
        (r"privileged:\s*true", "SAST-K8S-PRIV", "security", "Privileged container is forbidden"),
        (r"allowPrivilegeEscalation:\s*true", "SAST-K8S-PRIVESC", "security", "allowPrivilegeEscalation must be false"),
        (r"runAsNonRoot:\s*false|runAsUser:\s*0\b", "SAST-K8S-ROOT", "security", "Containers must not run as root"),
        (r"hostNetwork:\s*true|hostPID:\s*true", "SAST-K8S-HOST", "security", "hostNetwork/hostPID is forbidden"),
    ]
    for lineno, line in enumerate(lines, start=1):
        for pattern, rule, cat, msg in helm_rules:
            if re.search(pattern, line):
                findings.append(Finding(path_str, lineno, rule, cat, msg))
    return findings


def scan_path(target: Path) -> tuple[int, list[Finding]]:
    """Scan a file or directory and return (files_scanned, findings)."""
    findings: list[Finding] = []
    scanned = 0
    for item in _iter_source_files(target):
        ext = item.suffix.lower()
        is_helm = ext in {".yaml", ".yml", ".tpl"} and any(p in item.parts for p in ("charts", "helm", "templates"))
        if ext not in {".py", ".ts", ".tsx"} and not is_helm:
            continue
        scanned += 1
        text = item.read_text(encoding="utf-8", errors="replace")
        if ext == ".py":
            findings.extend(_analyze_python(item, text))
        elif ext in {".ts", ".tsx"}:
            findings.extend(_analyze_ts(item, text))
        else:
            findings.extend(_analyze_helm(item, text))
    return scanned, findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Run SAST & complexity checks.")
    parser.add_argument("--path", default=".", help="File or directory to scan")
    parser.add_argument("--json", action="store_true", help="Output JSON summary")
    args = parser.parse_args()

    scanned, findings = scan_path(Path(args.path))
    summary = {
        "filesScanned": scanned,
        "totalFindings": len(findings),
        "byCategory": {
            cat: sum(1 for f in findings if f.category == cat)
            for cat in ("security", "complexity", "size", "signature", "quality", "syntax")
        },
        "findings": [asdict(f) for f in findings],
    }
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"SAST Scan: {scanned} file(s) scanned, {len(findings)} finding(s).")
        for f in findings:
            print(f"[{f.rule}] {f.file}:{f.line} ({f.category}) {f.message}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
