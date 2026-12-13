#!/usr/bin/env python3
"""
maxel_audit.py — Local 5-axis Paxel readiness scorer & read-only session scope inspector.

Zero third-party dependencies (Python 3.9+ stdlib only).
Never modifies repository files, never modifies local agent transcripts, and
never contacts external APIs.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    ".next",
    "target",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
}

TEST_DIR_NAMES = {"test", "tests", "__tests__", "spec", "specs"}
TEST_FILE_PATTERNS = (
    re.compile(r"^test_.*\.(py|ts|tsx|js|jsx|go|rs|rb)$", re.I),
    re.compile(r".*[._](test|spec)\.(py|ts|tsx|js|jsx|go|rs|rb|java|kt|swift)$", re.I),
)


@dataclass
class AxisResult:
    key: str
    code: str
    label: str
    score: float
    max_score: float = 10.0
    evidence: list[str] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)


def _run_git(repo: Path, args: list[str]) -> tuple[bool, str]:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return proc.returncode == 0, proc.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return False, ""


def _walk_files(repo: Path) -> list[Path]:
    found: list[Path] = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for fname in files:
            found.append(Path(root) / fname)
    return found


def _read_text_safe(path: Path, max_bytes: int = 120_000) -> str:
    try:
        data = path.read_bytes()[:max_bytes]
        return data.decode("utf-8", errors="ignore")
    except OSError:
        return ""


def _rel(path: Path, repo: Path) -> str:
    try:
        return str(path.relative_to(repo))
    except ValueError:
        return str(path)


def _collect_git_stats(repo: Path) -> dict[str, Any]:
    ok, _ = _run_git(repo, ["rev-parse", "--is-inside-work-tree"])
    if not ok:
        return {
            "is_git": False,
            "is_shallow": False,
            "commit_count": 0,
            "issue_pr_refs": 0,
            "net_negative_commits": 0,
            "recent_subjects": [],
            "focused_commits": 0,
        }

    _, shallow_raw = _run_git(repo, ["rev-parse", "--is-shallow-repository"])
    is_shallow = shallow_raw.strip().lower() == "true"

    _, count_raw = _run_git(repo, ["rev-list", "--count", "HEAD"])
    commit_count = int(count_raw) if count_raw.isdigit() else 0

    _, log_raw = _run_git(repo, ["log", "-n", "40", "--pretty=format:%s"])
    subjects = [line for line in log_raw.splitlines() if line.strip()]
    issue_pr_refs = sum(
        1 for s in subjects if re.search(r"(#\d+|merge pull request|closes\s+#\d+)", s, re.I)
    )

    _, stat_raw = _run_git(repo, ["log", "-n", "40", "--numstat", "--pretty=format:===COMMIT==="])
    net_negative = 0
    focused = 0
    for block in stat_raw.split("===COMMIT==="):
        adds = 0
        dels = 0
        files = 0
        for line in block.splitlines():
            parts = line.split("\t")
            if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
                adds += int(parts[0])
                dels += int(parts[1])
                files += 1
        if files > 0:
            if dels > adds:
                net_negative += 1
            if (adds + dels) <= 450 and files <= 15:
                focused += 1

    return {
        "is_git": True,
        "is_shallow": is_shallow,
        "commit_count": commit_count,
        "issue_pr_refs": issue_pr_refs,
        "net_negative_commits": net_negative,
        "recent_subjects": subjects[:20],
        "focused_commits": focused,
    }


def score_execution_leverage(repo: Path, files: list[Path], git_info: dict[str, Any]) -> AxisResult:
    score = 0.0
    ev: list[str] = []
    gaps: list[str] = []

    if git_info["is_git"] and git_info["commit_count"] >= 6:
        score += 3.0
        ev.append(f"Git history has {git_info['commit_count']} commits")
    elif git_info["is_git"] and git_info["commit_count"] >= 2:
        score += 1.5
        ev.append(f"Git history has {git_info['commit_count']} commits")
        gaps.append("Build an evidence-dense cluster of 6-9 cohesive commits before profiling.")
    else:
        gaps.append("Initialize git and ship cohesive, reviewable commits (target 6-9 per cluster).")

    if git_info.get("is_shallow") and git_info["commit_count"] < 6:
        gaps.append("Shallow git clone detected — pass fetch-depth: 0 in CI checkout so full commit history is audited.")

    if git_info["focused_commits"] >= 3:
        score += 2.0
        ev.append(f"{git_info['focused_commits']} recent surgical/focused commits (<=450 LOC, <=15 files)")
    else:
        gaps.append("Keep commits surgical and scoped instead of large monolithic dumps.")

    if git_info["issue_pr_refs"] >= 2:
        score += 2.0
        ev.append(f"{git_info['issue_pr_refs']} commits reference issues or merged PRs (#ID)")
    else:
        gaps.append("Link commits to issues/PRs (issue -> branch -> PR -> merge).")

    ci_files = [
        f for f in files
        if ".github/workflows/" in _rel(f, repo).replace("\\", "/")
        or f.name in {"Makefile", "justfile", "Taskfile.yml"}
    ]
    if ci_files:
        score += 1.5
        ev.append(f"Verification automation found ({_rel(ci_files[0], repo)})")
    else:
        gaps.append("Add repeatable verification commands (CI workflow or Makefile/test script).")

    metric_hits = 0
    for f in files:
        if f.suffix.lower() == ".md":
            text = _read_text_safe(f, 40_000)
            if re.search(r"\b(latency|benchmark|passed|mutations?\s+killed|ms\b|%\b|numstat|outcome)\b", text, re.I):
                metric_hits += 1
                if metric_hits >= 2:
                    break
    if metric_hits >= 1:
        score += 1.5
        ev.append("Tracked verification or numeric outcomes found in markdown docs")
    else:
        gaps.append("Record concrete verification results or numeric outcomes in docs/evidence or PR notes.")

    return AxisResult("execution_leverage", "EL", "Execution Leverage", min(10.0, round(score, 1)), 10.0, ev, gaps)


def score_steering(repo: Path, files: list[Path]) -> AxisResult:
    score = 0.0
    ev: list[str] = []
    gaps: list[str] = []

    constitutions = [
        f for f in files
        if f.name in {"CLAUDE.md", "AGENTS.md", "GEMINI.md"}
        or ".cursor/rules/" in _rel(f, repo).replace("\\", "/")
    ]
    if constitutions:
        score += 3.0
        ev.append("Agent constitution/rules found: " + ", ".join(_rel(c, repo) for c in constitutions[:3]))
    else:
        gaps.append("Add a short CLAUDE.md or AGENTS.md with numbered, verifiable invariants.")

    decision_files = [
        f for f in files
        if re.search(r"(00_state|decisions?|adr|architecture)", f.stem, re.I) and f.suffix.lower() == ".md"
    ]
    if decision_files:
        score += 3.0
        ev.append("Decision/state log found: " + ", ".join(_rel(d, repo) for d in decision_files[:3]))
        combined = "\n".join(_read_text_safe(d, 50_000) for d in decision_files[:5])

        decision_ids = len(re.findall(r"\bD\d+\b|##\s*Decision|\|\s*D\d+\s*\|", combined))
        if decision_ids >= 3:
            score += 2.0
            ev.append(f"{decision_ids} numbered decisions recorded")
        else:
            gaps.append("Log at least 3 concrete owner decisions (D1, D2, D3) in docs/00_STATE.md.")

        if re.search(r"\b(reject|rejected|instead of|pivot|re-scop|overrode|constraint)\b", combined, re.I):
            score += 2.0
            ev.append("Recorded proposal rejections, constraints, or mid-course pivots found")
        else:
            gaps.append("Record rejected agent proposals WITH a one-line reason why they were rejected.")
    else:
        gaps.append("Create docs/00_STATE.md to log owner decisions, rejected proposals, and pivots.")

    return AxisResult("steering", "ST", "Steering", min(10.0, round(score, 1)), 10.0, ev, gaps)


def score_product_thinking(repo: Path, files: list[Path]) -> AxisResult:
    score = 0.0
    ev: list[str] = []
    gaps: list[str] = []

    readme = next((f for f in files if f.name.lower() == "readme.md" and f.parent == repo), None)
    if readme:
        text = _read_text_safe(readme, 60_000)
        if len(text.strip()) >= 300:
            score += 2.5
            ev.append("Substantive root README.md present")
        else:
            score += 1.0
            gaps.append("Expand README.md with clear user problem, usage, and failure/privacy expectations.")
    else:
        gaps.append("Add a root README.md explaining who the project serves and how to run it.")

    md_texts = "\n".join(
        _read_text_safe(f, 35_000) for f in files if f.suffix.lower() == ".md"
    )
    if re.search(r"\b(user[- ]trust|consent|privacy|harmed|trust defect|truthful|no[- ]accuracy)\b", md_texts, re.I):
        score += 3.0
        ev.append("User-trust / privacy / impact framing documented")
    else:
        gaps.append("Frame key user-facing decisions explicitly as user-trust invariants (who is harmed if it slips).")

    if re.search(r"\b(awaiting-human|fail[- ]closed|never invent|unknown value)\b", md_texts, re.I):
        score += 2.5
        ev.append("Fail-closed / awaiting-human invariant documented")
    else:
        gaps.append("Add a fail-closed rule: mark missing config/copy `awaiting-human` instead of inventing values.")

    trust_files = [
        f for f in files
        if f.name.upper() in {"LICENSE", "LICENSE.MD", "SECURITY.MD", "PRIVACY.MD"}
    ]
    if trust_files:
        score += 2.0
        ev.append("Project hygiene docs found: " + ", ".join(t.name for t in trust_files[:3]))
    else:
        gaps.append("Add LICENSE (and SECURITY.md if user-facing) for clear user boundaries.")

    return AxisResult("product_thinking", "PT", "Product Thinking", min(10.0, round(score, 1)), 10.0, ev, gaps)


def score_planning(repo: Path, files: list[Path]) -> AxisResult:
    score = 0.0
    ev: list[str] = []
    gaps: list[str] = []

    plan_files = [
        f for f in files
        if re.search(r"(^plan$|^roadmap$|implementation_plan|design_doc)", f.stem, re.I)
        and f.suffix.lower() == ".md"
    ]
    if not plan_files:
        gaps.append("Create a concise docs/PLAN.md (1-2 paragraphs + dependency order) BEFORE coding.")
        gaps.append("Record at least one honest adaptation when reality diverges from your initial plan.")
        return AxisResult("planning", "PL", "Planning", 0.0, 10.0, ev, gaps)

    score += 4.0
    ev.append("Plan file found: " + ", ".join(_rel(p, repo) for p in plan_files[:3]))
    combined = "\n".join(_read_text_safe(p, 50_000) for p in plan_files[:4])

    if re.search(r"(goal|objective|ordered steps|dependency|non-goals)", combined, re.I):
        score += 3.0
        ev.append("Plan specifies goal, ordered steps, or non-goals")
    else:
        gaps.append("Include clear goal, dependency order, and explicit non-goals in docs/PLAN.md.")

    if re.search(r"(adaptation|adapted|diverged|changed|re-scop|deviation)", combined, re.I):
        score += 3.0
        ev.append("Recorded plan adaptation / reality check found")
    else:
        gaps.append("Record at least one honest plan adaptation when implementation surfaces a surprise.")

    return AxisResult("planning", "PL", "Planning", min(10.0, round(score, 1)), 10.0, ev, gaps)


def score_engineering_quality(repo: Path, files: list[Path], git_info: dict[str, Any]) -> AxisResult:
    score = 0.0
    ev: list[str] = []
    gaps: list[str] = []

    test_files = [
        f for f in files
        if any(part.lower() in TEST_DIR_NAMES for part in f.relative_to(repo).parts[:-1])
        or any(pat.match(f.name) for pat in TEST_FILE_PATTERNS)
    ]
    if len(test_files) >= 3:
        score += 3.5
        ev.append(f"{len(test_files)} test files detected")
    elif len(test_files) >= 1:
        score += 2.0
        ev.append(f"{len(test_files)} test file(s) detected")
        gaps.append("Expand risk-calibrated tests for core/complex modules.")
    else:
        gaps.append("Add risk-calibrated tests (thorough tests on complex logic, smoke test on config).")

    evidence_files = [
        f for f in files
        if "evidence" in _rel(f, repo).lower() and f.suffix.lower() == ".md"
    ]
    all_md = "\n".join(_read_text_safe(f, 30_000) for f in files if f.suffix.lower() == ".md")
    if evidence_files or re.search(r"(mutation|red\s*->\s*green|killed\s+\d+)", all_md, re.I):
        score += 2.5
        ev.append(
            f"TDD / mutation verification evidence found ({_rel(evidence_files[0], repo)})"
            if evidence_files
            else "TDD / mutation check notes found in docs"
        )
    else:
        gaps.append("Add a TDD evidence note (docs/evidence/<id>.md) with red->green runs & >=3 killed mutations.")

    hygiene_files = [
        f for f in files
        if f.name in {
            ".gitignore",
            ".pre-commit-config.yaml",
            "pyproject.toml",
            "ruff.toml",
            "tsconfig.json",
            ".eslintrc.json",
            "eslint.config.js",
            "biome.json",
        }
    ]
    if hygiene_files:
        score += 2.0
        ev.append("Code quality / hygiene config found: " + ", ".join(h.name for h in hygiene_files[:3]))
    else:
        gaps.append("Add .gitignore and basic static analysis/linter config.")

    if git_info["net_negative_commits"] >= 1:
        score += 2.0
        ev.append(f"{git_info['net_negative_commits']} net-negative cleanup/simplification commit(s) in recent history")
    else:
        gaps.append("Ship a net-negative simplification commit deleting dead/draft code before wrapping up.")

    return AxisResult("engineering_quality", "EQ", "Engineering Quality", min(10.0, round(score, 1)), 10.0, ev, gaps)


def scan_local_sessions() -> list[dict[str, Any]]:
    """Read-only metadata inventory of common local AI coding-agent session paths."""
    home = Path.home()
    candidates = [
        ("Claude Code", home / ".claude" / "projects"),
        ("Codex CLI", home / ".codex" / "sessions"),
        ("Cursor (Linux)", home / ".config" / "Cursor" / "User" / "workspaceStorage"),
        ("Cursor (macOS)", home / "Library" / "Application Support" / "Cursor" / "User" / "workspaceStorage"),
        ("Antigravity", home / ".gemini" / "jetski" / "brain"),
    ]
    results: list[dict[str, Any]] = []
    for tool, path in candidates:
        if not path.exists():
            continue
        file_count = 0
        total_bytes = 0
        for root, _, fnames in os.walk(path):
            for fn in fnames:
                fp = Path(root) / fn
                try:
                    total_bytes += fp.stat().st_size
                    file_count += 1
                except OSError:
                    pass
        results.append(
            {
                "tool": tool,
                "path": str(path),
                "files": file_count,
                "size_mb": round(total_bytes / (1024 * 1024), 2),
            }
        )
    return results


def load_paxel_report(report_path: Path) -> dict[str, Any]:
    try:
        data = json.loads(report_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return {"error": "Report JSON root must be an object."}
        return data
    except (OSError, json.JSONDecodeError) as exc:
        return {"error": f"Could not read Paxel report: {exc}"}


MAXEL_ASCII_BANNER: tuple[tuple[str, str], ...] = (
    ("╔═════════╗", "  ███╗   ███╗ █████╗ ██╗  ██╗███████╗██╗     "),
    ("║ █▄   ▄█ ║", "  ████╗ ████║██╔══██╗╚██╗██╔╝██╔════╝██║     "),
    ("║ ██▀▄▀██ ║", "  ██╔████╔██║███████║ ╚███╔╝ █████╗  ██║     "),
    ("║ ██ ▀ ██ ║", "  ██║╚██╔╝██║██╔══██║ ██╔██╗ ██╔══╝  ██║     "),
    ("║ ██   ██ ║", "  ██║ ╚═╝ ██║██║  ██║██╔╝ ██╗███████╗███████╗"),
    ("╚═════════╝", "  ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝"),
)

_ANSI_RESET = "\033[0m"
_ANSI_BOLD = "\033[1m"
_ANSI_DIM = "\033[2m"
_ANSI_YC_TILE = "\033[1;97;48;5;202m"
_ANSI_YC_ORANGE = "\033[38;5;202m"
_ANSI_YC_CREAM = "\033[38;5;230m"
_ANSI_GRADIENT = (
    "\033[38;5;202m",  # YC Orange #FF6600
    "\033[38;5;202m",
    "\033[38;5;208m",
    "\033[38;5;214m",
    "\033[38;5;230m",  # YC Warm Cream
    "\033[38;5;248m",
)
_AXIS_ANSI = {
    "EL": "\033[38;5;202m",
    "ST": "\033[38;5;208m",
    "PT": "\033[38;5;42m",
    "PL": "\033[38;5;214m",
    "EQ": "\033[38;5;230m",
}


def _use_color(no_color: bool = False) -> bool:
    if no_color or os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    return sys.stdout.isatty()


def format_ascii_banner(color: bool = False) -> str:
    lines: list[str] = []
    for idx, (badge, word) in enumerate(MAXEL_ASCII_BANNER):
        if color:
            lines.append(
                f"  {_ANSI_YC_TILE} {badge} {_ANSI_RESET}"
                f"{_ANSI_BOLD}{_ANSI_GRADIENT[idx]}{word}{_ANSI_RESET}"
            )
        else:
            lines.append(f"  {badge}{word}")
    tagline = "  Y Combinator (YC) Paxel · 5-Axis Local Readiness CLI"
    lines.append(f"{_ANSI_YC_ORANGE}{_ANSI_BOLD}{tagline}{_ANSI_RESET}" if color else tagline)
    return "\n".join(lines)


def _bar(score: float, width: int = 10) -> str:
    filled = max(0, min(width, round(score)))
    return "█" * filled + "░" * (width - filled)


def print_report(result: dict[str, Any], *, show_banner: bool = True, color: bool = False) -> None:
    total = result["total_score"]
    grade = (
        "Paxel-Ready"
        if total >= 42
        else "Solid — Polish Gaps"
        if total >= 32
        else "Early — Add Evidence"
    )
    if show_banner:
        print()
        print(format_ascii_banner(color=color))

    header = f"  MAXEL LOCAL READINESS AUDIT  ·  {total:4.1f} / 50.0  ({grade})"
    box_w = max(64, len(header) + 2)
    border_c = "\033[38;5;42m" if (color and total >= 42) else ("\033[38;5;214m" if color else "")
    rst = _ANSI_RESET if color else ""
    bold = _ANSI_BOLD if color else ""
    dim = _ANSI_DIM if color else ""
    print(f"\n{border_c}╔{'═' * box_w}╗{rst}")
    print(f"{border_c}║{bold}{header:<{box_w}}{rst}{border_c}║{rst}")
    print(f"{border_c}╚{'═' * box_w}╝{rst}")
    print(f"  {dim}Repo:{rst} {result['repo']}\n")

    for ax in result["axes"]:
        bar = _bar(ax["score"])
        ax_c = _AXIS_ANSI.get(ax["code"], "") if color else ""
        print(f"  {ax_c}{bold}[{ax['code']}]{rst} {ax['label']:<20} {ax_c}{bar}{rst}  {bold}{ax['score']:4.1f}/10{rst}")
        for item in ax["evidence"]:
            ok_c = "\033[38;5;42m" if color else ""
            print(f"       {ok_c}✓{rst} {item}")
        for gap in ax["gaps"]:
            gap_c = "\033[38;5;214m" if color else ""
            print(f"       {gap_c}→{rst} {gap}")
        print()

    if "sessions" in result:
        print("── Local Agent Transcript Inventory (Read-Only) ───────────────")
        if not result["sessions"]:
            print("  No local Claude Code / Codex / Cursor transcript dirs detected.\n")
        else:
            for s in result["sessions"]:
                print(f"  • {s['tool']:<15} {s['files']:>5} files  ({s['size_mb']:>6.2f} MB)  {s['path']}")
            print(
                "\n  Tip: Scope official Paxel uploads to personal/OSS projects only\n"
                "  (e.g. inspect upload.sh first and pass --project / --since).\n"
            )

    if "official_report" in result:
        print("── Loaded Official Paxel Report ───────────────────────────────")
        rep = result["official_report"]
        if "error" in rep:
            print(f"  ! {rep['error']}\n")
        else:
            print(json.dumps(rep, indent=2))
            print()

    print("── Check Official Score ───────────────────────────────────────")
    print("  1. Inspect official script: curl -fsSL https://paxel.ycombinator.com/upload.sh -o /tmp/paxel-upload.sh")
    print("  2. Run official Paxel scoped to this repo.")
    print("  3. View official scores & token at: https://paxel.ycombinator.com\n")


STARTER_TEMPLATES: dict[str, str] = {
    "CLAUDE.md": """# Project Engineering Invariants

## Verification Commands
- Tests: `<awaiting-human: exact test command>`
- Lint / Types: `<awaiting-human: exact lint command>`

## Non-Negotiable Invariants
1. **Plan first:** Update `docs/PLAN.md` (1-2 paragraphs + dependency order) before editing code.
2. **Fail closed:** Never invent missing config, copy, or secrets. Mark unknown values `awaiting-human` with owner and single blocking question.
3. **Risk-calibrated tests:** Complex logic requires red -> green TDD + >=3 killed mutations; simple config gets a lean smoke test.
4. **Honest errors:** Surface exact root causes; never mask failures with silent fallbacks.
5. **Simplify before merge:** Delete unused drafts and dead code before closing an issue.
""",
    "docs/PLAN.md": """# Implementation Plan

## Goal & User Trust
<awaiting-human: 1 short paragraph describing what we are shipping and who is harmed if an invariant slips.>

## Ordered Steps
1. <Step 1 — contract / failing test>
2. <Step 2 — core implementation>
3. <Step 3 — verification and cleanup>

## Non-Goals
- <Explicitly out of scope>

## Adaptations
- Record any mid-flight divergence from the initial plan here with why it changed.
""",
    "docs/00_STATE.md": """# Project State & Owner Decisions

## Blocking Unknowns (`awaiting-human`)
- None yet.

## Decision Log
| ID | Date | Decision | Rejected Alternative | Why |
| :--- | :--- | :--- | :--- | :--- |
| D1 | YYYY-MM-DD | <Owner choice> | <Rejected first proposal> | <Concrete reason> |
""",
    "docs/evidence/README.md": """# Verification Evidence

Add one short file per non-trivial issue (`<issue-id>.md`) recording:
- Red -> green -> refactor test runs
- At least 3 killed mutation checks on complex logic
- Final `git diff --numstat` cleanup summary
""",
}


def scaffold_repo(repo: Path) -> dict[str, list[str]]:
    """Create starter Paxel-ready engineering docs without overwriting existing files."""
    created: list[str] = []
    skipped: list[str] = []
    for rel_path, content in STARTER_TEMPLATES.items():
        target = repo / rel_path
        if target.exists():
            skipped.append(rel_path)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(rel_path)
    return {"created": created, "skipped": skipped}


def format_markdown(result: dict[str, Any]) -> str:
    total = result["total_score"]
    lines = [
        f"### Maxel Local Readiness: **{total:.1f} / 50.0**",
        "",
        "| Axis | Score | Evidence / Next Action |",
        "| :--- | :---: | :--- |",
    ]
    for ax in result["axes"]:
        summary = ax["evidence"][0] if ax["evidence"] else (ax["gaps"][0] if ax["gaps"] else "—")
        lines.append(f"| **{ax['code']}** · {ax['label']} | `{ax['score']:.1f}/10` | {summary} |")
    return "\n".join(lines)


def audit_repo(
    repo: Path,
    include_sessions: bool = False,
    paxel_report: Path | None = None,
) -> dict[str, Any]:
    repo = repo.resolve()
    files = _walk_files(repo)
    git_info = _collect_git_stats(repo)

    axes = [
        score_execution_leverage(repo, files, git_info),
        score_steering(repo, files),
        score_product_thinking(repo, files),
        score_planning(repo, files),
        score_engineering_quality(repo, files, git_info),
    ]
    total = round(sum(a.score for a in axes), 1)
    payload: dict[str, Any] = {
        "repo": str(repo),
        "total_score": total,
        "max_score": 50.0,
        "axes": [asdict(a) for a in axes],
        "git": git_info,
    }
    if include_sessions:
        payload["sessions"] = scan_local_sessions()
    if paxel_report is not None:
        payload["official_report"] = load_paxel_report(paxel_report)
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="maxel_audit",
        description="Score a local repo's Paxel readiness (/50) across all 5 axes and inspect local transcript scope.",
    )
    parser.add_argument("--repo", default=".", help="Path to the repository to audit (default: current directory)")
    parser.add_argument(
        "--init",
        action="store_true",
        help="Scaffold starter CLAUDE.md, docs/PLAN.md, docs/00_STATE.md, and docs/evidence/ (never overwrites existing files)",
    )
    parser.add_argument(
        "--scan-sessions",
        action="store_true",
        help="List local AI coding-agent transcript folders (read-only metadata) to check privacy scope",
    )
    parser.add_argument(
        "--paxel-report",
        type=Path,
        default=None,
        help="Optional path to a saved local Paxel JSON report to display alongside readiness",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json", "markdown"),
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument("--json", action="store_true", help="Shorthand for --format json")
    parser.add_argument(
        "--min-score",
        type=float,
        default=None,
        help="Exit with code 1 if local readiness score is below this threshold (useful for CI gates)",
    )
    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Suppress the CLI ASCII art header in text output",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable ANSI colors in text output",
    )
    args = parser.parse_args(argv)

    repo_path = Path(args.repo)
    if not repo_path.is_dir():
        print(f"Error: repository path does not exist or is not a directory: {repo_path}", file=sys.stderr)
        return 2

    scaffold_summary: dict[str, list[str]] | None = None
    if args.init:
        scaffold_summary = scaffold_repo(repo_path.resolve())

    result = audit_repo(repo_path, include_sessions=args.scan_sessions, paxel_report=args.paxel_report)
    if scaffold_summary is not None:
        result["scaffold"] = scaffold_summary

    fmt = "json" if args.json else args.format
    if fmt == "json":
        print(json.dumps(result, indent=2))
    elif fmt == "markdown":
        print(format_markdown(result))
    else:
        if scaffold_summary is not None:
            print("\n── Starter Scaffolding (--init) ───────────────────────────────")
            for p in scaffold_summary["created"]:
                print(f"  + Created {p}")
            for p in scaffold_summary["skipped"]:
                print(f"  · Kept existing {p}")
        print_report(
            result,
            show_banner=not args.no_banner,
            color=_use_color(no_color=args.no_color),
        )

    if args.min_score is not None and result["total_score"] < args.min_score:
        print(
            f"Readiness gate failed: {result['total_score']:.1f}/50.0 < required {args.min_score:.1f}/50.0",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
