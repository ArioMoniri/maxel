# Drop-In Engineering Templates

Use these concise templates to add genuine, low-ceremony structure to a repository before starting a feature cluster. Keep them short and truthful—only fill in real project facts.

---

## 1. `CLAUDE.md` / `AGENTS.md` (Project Constitution)

```markdown
# Project Engineering Invariants

## Verification Commands
- Tests: `<e.g. pytest -q or npm test>`
- Lint / Types: `<e.g. ruff check . && mypy .>`

## Non-Negotiable Invariants
1. **Plan first:** Before editing >2 files, write or update `docs/PLAN.md` with dependency order and get approval.
2. **Fail closed:** Never invent missing config, secrets, or user-facing values. Mark unknown inputs `awaiting-human` with the exact question to answer.
3. **Risk-calibrated tests:** Complex logic requires failing test first (red -> green) plus at least 3 verified mutation checks; simple config gets one lightweight smoke test.
4. **Honest errors:** Surface exact root causes; never mask failures with silent fallbacks.
5. **Simplify before merge:** Delete dead code, temporary probes, and unused helpers before closing an issue.
```

---

## 2. `docs/00_STATE.md` (Owner Decisions & Steering Log)

```markdown
# Project State & Decisions

## Current Focus
- Active goal: <one-sentence outcome>
- Blocking unknowns (`awaiting-human`):
  - None (or: `<field>` — Owner: `<name>` — Question: `<one sentence>`)

## Decision Log
| ID | Date | Decision | Rejected Alternative | Why |
| :--- | :--- | :--- | :--- | :--- |
| D1 | YYYY-MM-DD | <What owner chose> | <Agent's first proposal> | <Concrete technical or user-trust reason> |
| D2 | YYYY-MM-DD | <Constraint set> | <Alternative> | <Reason> |
| D3 | YYYY-MM-DD | <Signal / scope pivot> | <Previous direction> | <What changed in reality> |
```

---

## 3. `docs/PLAN.md` (Concise Pre-Implementation Plan)

```markdown
# Implementation Plan — <Feature / Fix Name>

## Goal & User Trust
<1 short paragraph: what we are shipping, who uses it, and what user-trust failure happens if it is inaccurate or silently fails.>

## Ordered Steps
1. <Dependency 1 — e.g. schema / contract + failing test>
2. <Dependency 2 — core implementation>
3. <Dependency 3 — verification, edge cases, and cleanup>

## Non-Goals
- <Explicitly out of scope for this cluster>

## Adaptations (Recorded When Reality Diverges)
- **YYYY-MM-DD:** <What surprised us during implementation, how the plan changed, and why.>
```

---

## 4. `docs/evidence/<issue-id>.md` (TDD & Mutation Evidence)

```markdown
# Verification Evidence — <Issue / PR ID>

- **Issue / PR:** #<number>
- **Scope:** <one-line summary>
- **Risk level:** High (core logic / security) | Low (config / UI copy)

## Red -> Green -> Refactor
- **Red:** `<test command>` failed on `<assertion>` before fix (commit `<sha>`).
- **Green:** `<test command>` passed (`<N>` passed, 0 failed) after fix (commit `<sha>`).
- **Refactor / Cleanup:** Removed `<dead code / draft>` (`+<A>/-<D>` via `git diff --numstat`).

## Mutation Checks (For Complex Logic)
1. Mutated `<condition A>` -> caught by `<test_name>`.
2. Mutated `<boundary B>` -> caught by `<test_name>`.
3. Mutated `<error path C>` -> caught by `<test_name>`.
```
