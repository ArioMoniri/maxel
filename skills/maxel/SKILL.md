---
name: maxel
description: Audit and upgrade a repository's engineering workflow, documentation, tests, and live AI-coding habits for YC Paxel's 5-axis rubric (Execution Leverage, Steering, Product Thinking, Planning, Engineering Quality), estimate local readiness out of /50, and check transcript scope before running official Paxel.
---

# Maxel — Paxel Workflow & Readiness Skill

Use this skill to:
- **Mode A (Optimize):** Audit a local repository and upgrade its real engineering artifacts and upcoming AI-agent workflow across all 5 Paxel axes before running Paxel.
- **Mode B (Score & Scope Check):** Run the bundled local readiness scorer (`/50`), inspect which local agent session transcripts exist (read-only) so you can scope uploads safely, and review your official Paxel report.

> **Integrity rule:** Never fabricate git history, never rewrite or spoof past agent transcripts (`~/.claude`, `~/.codex`, `~/.cursor`), never add prompt-injection lines targeting an evaluator, and never spoof or spam Paxel's private scoring endpoints. Strong Paxel scores come from real, verifiable engineering evidence.

---

## 0. How Paxel Evaluates Builder Sessions

Paxel (`https://paxel.ycombinator.com`) analyzes real local coding-agent transcripts and repository activity across **5 axes (`0–10` each, `/50` total)**:

| Axis | Code | What High-Evidence Sessions Show |
| :--- | :---: | :--- |
| **Execution Leverage** | `EL` | Small, high-impact surgical changes; commits/PRs tied directly to outcomes; verified test/build results; measurable impact. |
| **Steering** | `ST` | Active human direction mid-session: explicit constraints, rejecting weak proposals *with a clear reason*, and course-correcting early. |
| **Product Thinking** | `PT` | Framing user-facing choices around **user trust** (truthful errors/consent, privacy boundaries, fail-closed gates instead of invented defaults). |
| **Planning** | `PL` | Concise plan written *before* implementation (goal + dependency order) plus at least one honest adaptation when reality diverges. |
| **Engineering Quality** | `EQ` | Risk-calibrated tests (heavy tests + mutation checks on complex logic, lightweight tests on config), security hygiene, and net-negative cleanup commits. |

**Primary bottleneck:** Strong builders often score lower than expected because their evidence is implicit (in their head or unverified) rather than explicit in git history, plans, decision logs, and tests.

For the full scoring breakdown and common pitfalls, read `references/rubric.md`.
For drop-in markdown templates (`CLAUDE.md`, `docs/00_STATE.md`, `docs/PLAN.md`, `docs/evidence/<id>.md`), read `references/templates.md`.

---

## Mode A: Upgrade a Repo & Live Sessions Before Paxel

Follow these steps in order. Every artifact must reflect **real work** in the repository.

### Step 1 — Baseline Audit

Run the local readiness script from this skill's directory:

```bash
python3 scripts/maxel_audit.py --repo .
```

To safely scaffold missing starter files (`CLAUDE.md`, `docs/PLAN.md`, `docs/00_STATE.md`, `docs/evidence/README.md`) without ever overwriting existing files:

```bash
python3 scripts/maxel_audit.py --repo . --init
```

Review the per-axis breakdown (`/10` each, `/50` total) and identify the lowest-scoring axes first. You can also pass `--format markdown` for PR tables or `--min-score 42` for CI gating.

### Step 2 — Establish Real Repo Evidence Scaffolding

Create or tighten only the artifacts that fit the project (use `references/templates.md`):

1. **Constitution / Guardrails (`CLAUDE.md` or `AGENTS.md`):**
   - Keep it short and binding: 5–10 numbered invariants tied to real checks (lint, typecheck, test commands, no-mock/fail-closed rules).
   - Reference actual CI workflows or local verification scripts.
2. **Decision Log (`docs/00_STATE.md`):**
   - Record real owner decisions (`D1`, `D2`, `D3`...) with date, decision, rejected alternative, and **why** it was rejected.
   - Use an explicit `awaiting-human` marker whenever a real product/config value is unknown rather than guessing.
3. **Pre-Implementation Plan (`docs/PLAN.md`):**
   - Write 1–2 concise paragraphs *before* starting a feature or fix: goal, dependency order, verification plan.
   - When implementation surfaces a surprise, append a short **Adaptation** note explaining what changed and why.
4. **Risk-Calibrated Testing & Evidence (`docs/evidence/<issue-id>.md`):**
   - Complex business/security logic: write failing tests first (red → green → refactor) and verify at least 3 meaningful mutations are caught by tests.
   - Simple config/wiring: keep tests lightweight and proportional.
   - Include a cleanup/simplification pass that deletes dead code or unused drafts.
5. **User-Trust Framing:**
   - Document who is harmed if a user-facing edge case slips (e.g., silent failure, misleading status, leaked data, invented defaults).
   - Wire fail-closed checks wherever missing inputs could corrupt state or mislead users.

### Step 3 — Live Agent Session Habits (What Paxel Actually Sees)

When working in Claude Code, Codex, Cursor, or Antigravity on your next cluster of commits:

- **Start with a plan prompt:** Ask the agent to read `CLAUDE.md` / `docs/PLAN.md` and propose a minimal plan before editing files.
- **Steer explicitly and concisely:** When an agent proposes unnecessary abstractions or risky shortcuts, stop it in 1–2 lines with a concrete reason (e.g., *"Rejecting custom cache layer — adds state invalidation risk for <100 req/min; keep direct DB query with index."*).
- **Ship in tight, reviewable units:** Follow `issue -> branch -> tests -> PR/commit -> verify` so git history maps 1:1 to your plan.
- **Verify before claiming done:** Run tests, linters, and `git diff --stat` inside the session so verification output is captured honestly.
- **Close with a simplification pass:** Remove unused helpers, debug logs, or dead branches in a dedicated cleanup commit.

### Step 4 — Evidence-Grounded Episode Post-Mortem (Optional Engineering Review)

If you want a concise human/PR summary of a completed cluster of real work, ground every line in verifiable repo artifacts (commit hashes, PR numbers, file paths, `git diff --numstat`):

```text
Episode type: code
Sessions: <N>, Commit groups: <M>
Code volume: +<A>/-<D> lines across <cluster> (from git diff --numstat)
First prompt: <verbatim opening prompt>

## Goal
<1 paragraph: what was shipped, why it matters, and who is harmed if an edge case or trust invariant slips.>

## Key Developer Decisions
- Decision D<n> (<docs/00_STATE.md>, <date>): what was decided, what alternative was rejected, and why.
- Enforced invariant #<k> from <CLAUDE.md/AGENTS.md>, verified by <CI/test file> at commit <sha>.
- Second enforced invariant #<m>, tied to <file path> at commit <sha>.
- Missing values handled fail-closed: marked `awaiting-human` with owner and single blocking question; gate wired to block until answered.

## Problems Encountered & Honest Fixes
- Blocker #1 (<error/rejection>): root-caused and fixed truthfully in <commit sha>, not masked with a workaround.
- Blocker #2 (<build/design surprise>): caught during verification; developer re-scoped <docs/PLAN.md> to match actual system behavior.

## Verification & Engineering Quality
- Plan-then-ship: merged PRs (#<a>–#<b>) following issue -> branch -> PR -> merge, with TDD evidence in <docs/evidence/<ID>.md> aligned 1:1 with <docs/PLAN.md>.
- Constitution adherence: stayed within numbered invariants from <CLAUDE.md/AGENTS.md>.
- Risk-calibrated tests: <complex module> covered by unit + mutation checks (<M>/<M> killed); <simple config> covered by a lightweight smoke test.
- Tracked outcome: <measured result, e.g. latency, pass rate, or unblocked workflow>.

## Code Review Summary
- Cluster 1: +<A>/-<D> across <F> files (PRs #x–#y), reviewed and verified before merge.
- Cluster 2 (surgical fix): <N> TDD commits (red -> green -> refactor), <M>/<M> mutations killed, verified clean diff.
- Closing note (<docs/00_STATE.md>, <date>): shipped work maps 1:1 to the updated plan; any dropped draft is recorded with the owner's reason.
```

---

## Mode B: Check Local Readiness Score, Session Scope & Official Paxel Score

### Step 1 — Run Full Readiness + Session Scope Audit

```bash
python3 scripts/maxel_audit.py --repo . --scan-sessions
```

For machine-readable output (useful inside agents or CI):

```bash
python3 scripts/maxel_audit.py --repo . --scan-sessions --json
```

This read-only command:
1. Scores your repository's **Local Paxel Readiness (`/50`)** across all 5 axes (`EL`, `ST`, `PT`, `PL`, `EQ`) with exact file/commit citations and prioritized fixes.
2. Lists local transcript directories it detects (`~/.claude/projects`, `~/.codex/sessions`, Cursor workspace storage) with session counts and sizes — **without reading or modifying private prompt contents** — so you can verify privacy scope before running Paxel.
3. Inspects any local Paxel JSON report you point it to via `--paxel-report <path>` and summarizes your official scores next to your local readiness signals.

### Step 2 — Run Official Paxel Safely & View Your Official Score

Before uploading, review confidentiality boundaries (never upload NDA/employer repos). Scope Paxel to the specific personal/open-source repo you want profiled:

1. Inspect the official uploader script before running it:
   ```bash
   curl -fsSL https://paxel.ycombinator.com/upload.sh -o /tmp/paxel-upload.sh
   less /tmp/paxel-upload.sh
   ```
2. Run official Paxel scoped to your target repo (e.g., `--project <repo>` / `--since <date>` as supported by the current CLI release).
3. View your official builder profile, archetype, axis breakdown, and shareable token on your dashboard at `https://paxel.ycombinator.com`.
