<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
  <img alt="maxel — Paxel workflow skill and local 5-axis scorer" src="./assets/hero-dark.svg" width="100%" />
</picture>

<br />

[![CI](https://github.com/ArioMoniri/maxel/actions/workflows/ci.yml/badge.svg)](https://github.com/ArioMoniri/maxel/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-22C55E?style=flat-square)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-38BDF8?style=flat-square&logo=python&logoColor=white)](./skills/maxel/scripts/maxel_audit.py)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-FF6600?style=flat-square)](./skills/maxel/SKILL.md)
[![Zero Dependencies](https://img.shields.io/badge/deps-zero-A78BFA?style=flat-square)](#)

</div>

**Most builders leave 10–15 points on the table in YC Paxel—not because they code poorly, but because their evidence stays in their head.**

`maxel` is a drop-in AI agent skill + zero-dependency local scorer that audits your repo across all **5 Paxel axes (`/50`)**, wires cleaner planning/steering/TDD habits into your coding agents *before* you ship, and checks your local transcript privacy scope before you run official Paxel.

---

### ⚡ Install in 10 Seconds

```bash
# Universal (Claude Code, Codex, Cursor, Antigravity, OpenCode)
npx skills add ArioMoniri/maxel
```

No Node? Use the shell installer directly:

```bash
curl -fsSL https://raw.githubusercontent.com/ArioMoniri/maxel/main/install.sh | bash
```

Then score any local repo right away:

```bash
python3 .agents/skills/maxel/scripts/maxel_audit.py --repo . --scan-sessions
```

<div align="center">
  <img src="./assets/maxel-demo.gif" alt="maxel local readiness audit terminal animation" width="88%" />
</div>

---

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/axes-pulse.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/axes-pulse-light.svg" />
    <img src="./assets/axes-pulse.svg" alt="EL ST PT PL EQ five axes" width="100%" />
  </picture>
</div>

### 🧭 Two Modes, One Skill

- 🛠️ **Mode A — Harden Repo & Live Sessions:** Audits gaps, adds lightweight scaffolding (`CLAUDE.md`, `docs/PLAN.md`, `docs/00_STATE.md`, `docs/evidence/`), and steers your *next* agent sessions toward real TDD, recorded trade-offs, and fail-closed defaults.
- 📊 **Mode B — Check Score & Scope:** Computes a deterministic local readiness score (`/50`), lists local `~/.claude`, `~/.codex`, and Cursor session folders (read-only metadata) so you don't accidentally upload employer/NDA code, and compares against any saved official Paxel JSON report.

---

<details>
<summary><b>🔌 Wire into Your AI Coding Agent (Claude Code, Codex, Cursor, Antigravity, OpenCode)</b></summary>
<br />

| Harness | Command | Installed Path |
| :--- | :--- | :--- |
| **Claude Code** | `./install.sh --target claude` | `.claude/skills/maxel/SKILL.md` |
| **Codex CLI / OpenCode** | `./install.sh --target codex` | `.agents/skills/maxel/SKILL.md` |
| **Cursor** | `./install.sh --target cursor` | `.agents/skills/maxel/` + `.cursor/rules/maxel.mdc` |
| **Antigravity** | `./install.sh --target antigravity` | `.agents/skills/maxel/SKILL.md` |
| **All at once (Global)** | `./install.sh --target all --global` | `~/.agents/skills/maxel/` + detected harness dirs |

Want to drop the rules straight into an existing `CLAUDE.md`, `AGENTS.md`, or `GEMINI.md`? Copy [`adapters/AGENTS.snippet.md`](./adapters/AGENTS.snippet.md).

**Starter prompt once installed:**
> *"Use the `maxel` skill to audit this repo's Paxel readiness, show me our `/50` score, and help me fix the weakest axis before our next feature cluster."*

</details>

<details>
<summary><b>🎯 The 5 Paxel Axes (What Actually Moves the Needle)</b></summary>
<br />

| Axis | Weight | High-Evidence Signal |
| :--- | :---: | :--- |
| 🚀 **Execution Leverage (`EL`)** | `/10` | Small surgical commits (6–9 commit cluster), issue/PR links, repeatable CI/test commands, tracked numeric outcomes. |
| 🎛️ **Steering (`ST`)** | `/10` | Explicit `CLAUDE.md`/`AGENTS.md` invariants + `docs/00_STATE.md` logging >=3 real owner decisions, rejected proposals *with reasons*, and pivots. |
| 🤝 **Product Thinking (`PT`)** | `/10` | Naming who gets harmed if an edge case slips; truthful errors/consent; fail-closed gates (`awaiting-human` instead of invented defaults). |
| 🗺️ **Planning (`PL`)** | `/10` | Short 1–2 paragraph `docs/PLAN.md` written *before* coding + at least one honest adaptation when implementation diverges. |
| 🧪 **Engineering Quality (`EQ`)** | `/10` | Risk-calibrated tests (TDD + >=3 killed mutations on tricky logic, lean test on config) and a net-negative cleanup commit deleting dead code. |

Full rubric & anti-patterns live in [`skills/maxel/references/rubric.md`](./skills/maxel/references/rubric.md). Drop-in templates live in [`skills/maxel/references/templates.md`](./skills/maxel/references/templates.md).

</details>

<details>
<summary><b>🔍 Checking Your Local Readiness vs. Official Paxel Score</b></summary>
<br />

1. **Local pre-flight score (instant, offline, zero quota used):**
   ```bash
   python3 .agents/skills/maxel/scripts/maxel_audit.py --repo . --scan-sessions
   ```
   - Add `--init` to scaffold starter `CLAUDE.md`, `docs/PLAN.md`, `docs/00_STATE.md`, and `docs/evidence/` (fail-closed: never overwrites existing files).
   - Add `--format markdown` for a pasteable PR readiness table, or `--json` for agent/CI consumption.
   - Add `--min-score 42` as a CI or pre-push readiness gate (exits `1` if below threshold).

2. **Compare with a saved official Paxel report:**
   ```bash
   python3 .agents/skills/maxel/scripts/maxel_audit.py --repo . --paxel-report ~/paxel-report.json
   ```

3. **Run official Paxel safely (inspect before piping):**
   ```bash
   curl -fsSL https://paxel.ycombinator.com/upload.sh -o /tmp/paxel-upload.sh
   less /tmp/paxel-upload.sh
   ```
   Scope uploads to personal/OSS repos (avoid employer/NDA workspaces) and view your official score, archetype, and shareable token at [paxel.ycombinator.com](https://paxel.ycombinator.com).

</details>

<details>
<summary><b>🛡️ Integrity Boundary (What maxel Does &amp; Refuses to Do)</b></summary>
<br />

- ✅ **Does:** Audit real git history, docs, plans, tests, and decision logs; scaffold starter templates safely (`--init`); help you build stronger engineering evidence in real future sessions; show local transcript directory sizes before uploading.
- ❌ **Never does:** No prompt injection targeting Paxel's evaluator, no tampering with `~/.claude`/`~/.codex`/`~/.cursor` logs, no fabricated commits, and no spoofing or spamming `paxel-llm.ycombinator.com`.

</details>

<details>
<summary><b>✨ Brand Logos, 60fps Lottie JSON &amp; Animated Assets</b></summary>
<br />

GitHub's Markdown sanitizer strips `<script>` and `<lottie-player>` tags, so this README pairs **native animated SVGs** (dark/light `<picture>` aware) and an **animated terminal GIF** with raw **60fps Lottie v5.9.6 JSON** files plus an interactive showcase player:

- [`assets/logo.svg`](./assets/logo.svg) · [`assets/logo-light.svg`](./assets/logo-light.svg) — Standalone 512×512 geometric `M` + 5-axis vector marks
- [`assets/lottie/maxel-logo-reveal.json`](./assets/lottie/maxel-logo-reveal.json) — 60fps Trim-Path logo reveal (Lottie v5.9.6)
- [`assets/lottie/maxel-orbit.json`](./assets/lottie/maxel-orbit.json) — 60fps 5-axis orbital emblem + sonar pulse (Lottie v5.9.6)
- [`assets/lottie/score-meter.json`](./assets/lottie/score-meter.json) — 60fps 5-axis Trim-Path readiness gauge + `42/50` gate (Lottie v5.9.6)
- [`docs/preview.html`](./docs/preview.html) — Interactive `lottie-web` showcase with theme toggle, speed controls, and frame scrubber
- [`assets/hero-dark.svg`](./assets/hero-dark.svg) · [`assets/hero-light.svg`](./assets/hero-light.svg) · [`assets/axes-pulse.svg`](./assets/axes-pulse.svg) · [`assets/axes-pulse-light.svg`](./assets/axes-pulse-light.svg) · [`assets/maxel-demo.gif`](./assets/maxel-demo.gif)

</details>

---

<div align="center">
  <sub>MIT Licensed · Built for honest, high-signal AI engineering · <a href="https://github.com/ArioMoniri/maxel">ArioMoniri/maxel</a></sub>
</div>
