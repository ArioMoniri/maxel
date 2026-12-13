<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/yc-hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/yc-hero-light.svg" />
  <img alt="maxel — Y Combinator (YC) Paxel readiness skill and local 5-axis scorer" src="./assets/yc-hero-light.svg" width="100%" />
</picture>

<br />

[![CI](https://img.shields.io/github/actions/workflow/status/ArioMoniri/maxel/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/ArioMoniri/maxel/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-22C55E?style=flat-square)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-FF6600?style=flat-square&logo=python&logoColor=white)](./skills/maxel/scripts/maxel_audit.py)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-111111?style=flat-square)](./skills/maxel/SKILL.md)
[![Zero Dependencies](https://img.shields.io/badge/deps-zero-FF6600?style=flat-square)](#)

</div>

**Most builders leave 10–15 points on the table in Y Combinator (YC) Paxel—not because they code poorly, but because their engineering evidence stays in their head.**

`maxel` is an open-source **AI coding-agent skill** and **zero-dependency local CLI** that scores any repository across all **5 YC Paxel axes (`/50`)**, wires cleaner planning, steering, and TDD habits into Claude Code, Codex, Cursor, Antigravity, and OpenCode *before* you ship, and inspects local transcript folders (read-only) before you upload to official YC Paxel.

---

## Quick Start

Install the skill into your coding agents:

```bash
npx skills add ArioMoniri/maxel
```

Or install directly without Node:

```bash
curl -fsSL https://raw.githubusercontent.com/ArioMoniri/maxel/main/install.sh | bash
```

Audit any local repository right away:

```bash
python3 .agents/skills/maxel/scripts/maxel_audit.py --repo . --scan-sessions
```

<div align="center">
  <img src="./assets/yc-cli-demo.gif" alt="maxel running a local 5-axis YC Paxel readiness audit in the terminal" width="94%" />
</div>

---

## What `maxel` Audits

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/yc-axes-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/yc-axes-light.svg" />
    <img src="./assets/yc-axes-light.svg" alt="The 5 YC Paxel scoring axes: Execution, Steering, Product Trust, Planning, Quality" width="100%" />
  </picture>
</div>

<br />

| Axis | Score | What `maxel` Checks in Your Repo |
| :--- | :---: | :--- |
| **EL · Execution Leverage** | `/10` | Cohesive, surgical commits (6–9 commit clusters), issue/PR links, automated CI/test commands, and tracked numeric outcomes. |
| **ST · Steering** | `/10` | Explicit agent invariants (`CLAUDE.md` / `AGENTS.md`) plus `docs/00_STATE.md` recording real owner decisions, rejected proposals *with reasons*, and pivots. |
| **PT · Product Thinking** | `/10` | Clear user-trust framing, honest error/privacy boundaries, and fail-closed defaults (`awaiting-human` instead of invented config). |
| **PL · Planning** | `/10` | Concise `docs/PLAN.md` written before implementation plus honest adaptations when reality diverges from the initial plan. |
| **EQ · Engineering Quality** | `/10` | Risk-calibrated test coverage, TDD / mutation verification logs (`docs/evidence/`), and net-negative cleanup commits removing dead code. |

<div align="center">
  <img src="./assets/yc-readiness-gauge.gif" alt="maxel 5-axis YC Paxel readiness gauge passing the 42/50 pre-flight threshold" width="94%" />
</div>

Full scoring rubric and drop-in templates live in [`skills/maxel/references/rubric.md`](./skills/maxel/references/rubric.md) and [`skills/maxel/references/templates.md`](./skills/maxel/references/templates.md).

---

## Two Ways to Use `maxel`

### 1. Harden Your Repo & Live Agent Sessions

Scaffold missing engineering docs without touching any existing files (`--init` is strictly fail-closed):

```bash
python3 .agents/skills/maxel/scripts/maxel_audit.py --repo . --init
```

Then prompt your coding agent once the skill is installed:

> *"Use the `maxel` skill to audit this repo's YC Paxel readiness, show our `/50` breakdown, and help fix the weakest axis before our next feature cluster."*

### 2. Pre-Flight Readiness & Privacy Check Before Official YC Paxel

Run an instant offline audit and inspect which local `~/.claude`, `~/.codex`, Cursor, and Antigravity transcript folders exist (read-only metadata only) so you never accidentally upload employer or NDA workspaces:

<div align="center">
  <img src="./assets/yc-cli-art.png" alt="Example maxel terminal audit report showing 5-axis scores and read-only session inventory" width="96%" />
</div>

Compare your local audit alongside a saved official Paxel report:

```bash
python3 .agents/skills/maxel/scripts/maxel_audit.py --repo . --paxel-report ~/paxel-report.json
```

When you're ready to run official YC Paxel, always inspect the script before executing:

```bash
curl -fsSL https://paxel.ycombinator.com/upload.sh -o /tmp/paxel-upload.sh
less /tmp/paxel-upload.sh
```

View your official score, archetype, and shareable token at [paxel.ycombinator.com](https://paxel.ycombinator.com).

---

## Supported AI Coding Agents

| Coding Agent | Install Command | Installed Path |
| :--- | :--- | :--- |
| **Claude Code** | `./install.sh --target claude` | `.claude/skills/maxel/SKILL.md` |
| **Codex CLI / OpenCode** | `./install.sh --target codex` | `.agents/skills/maxel/SKILL.md` |
| **Cursor** | `./install.sh --target cursor` | `.agents/skills/maxel/` + `.cursor/rules/maxel.mdc` |
| **Antigravity** | `./install.sh --target antigravity` | `.agents/skills/maxel/SKILL.md` |
| **All Detected Agents (Global)** | `./install.sh --target all --global` | `~/.agents/skills/maxel/` + detected harness dirs |

Prefer pasting rules straight into an existing `CLAUDE.md`, `AGENTS.md`, or `GEMINI.md`? Grab [`adapters/AGENTS.snippet.md`](./adapters/AGENTS.snippet.md).

---

## CLI Reference & CI Gate

| Flag | Purpose |
| :--- | :--- |
| `--repo <path>` | Target repository directory (default: `.`) |
| `--init` | Safely scaffold starter `CLAUDE.md`, `docs/PLAN.md`, `docs/00_STATE.md`, and `docs/evidence/` (never overwrites existing files) |
| `--scan-sessions` | List local coding-agent transcript folders and sizes (read-only metadata) |
| `--min-score <N>` | Exit with code `1` if readiness score is below `N` (built for CI / pre-push gates) |
| `--format markdown\|json` | Output a pasteable PR Markdown table or machine-readable JSON |
| `--paxel-report <file>` | Display a saved official Paxel JSON report next to your local audit |
| `--no-banner` / `--no-color` | Plain terminal output without banner or ANSI colors |

Add a readiness check to GitHub Actions (use `fetch-depth: 0` so commit history is scored accurately):

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
- run: python3 skills/maxel/scripts/maxel_audit.py --repo . --min-score 42
```

---

## Integrity & Privacy Boundaries

- **Zero external dependencies:** Runs on Python 3.9+ standard library only, offline, with zero telemetry.
- **Fail-closed & non-destructive:** `--init` skips existing files, and `--scan-sessions` only checks directory sizes—it never reads or modifies private prompt transcripts.
- **Strictly honest:** `maxel` never injects prompts targeting Paxel's evaluator, never edits `~/.claude`/`~/.codex`/`~/.cursor` logs, never fabricates git history, and never contacts private YC Paxel scoring endpoints.

---

<div align="center">
  <sub>MIT Licensed · Built for honest, high-signal Y Combinator (YC) Paxel engineering · <a href="https://github.com/ArioMoniri/maxel">ArioMoniri/maxel</a></sub>
</div>
