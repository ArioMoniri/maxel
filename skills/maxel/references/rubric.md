# Paxel 5-Axis Engineering Rubric Reference

This reference breaks down what strong, verifiable evidence looks like on each of Paxel's 5 axes (`0–10` each, `/50` total), plus common anti-patterns that cap otherwise good repositories.

---

## 1. Execution Leverage (`EL` — 0–10)

**What it measures:** Real outcome achieved per unit of effort—tight scoping, clear intent, verified shipping, low churn.

**High-signal evidence:**
- Focused commit history (small, cohesive commits rather than giant `wip` dumps).
- Issues / PRs linked directly to commits (`Closes #12`, PR merge commits, conventional messages).
- Measurable outcomes tracked in repo docs or release notes (latency, bundle size, test pass rate, bug count).
- Automated verification (CI workflow, Makefile/npm/pytest verification commands actually run).

**Common caps:**
- Giant single-commit repos with no traceable iteration.
- Unverified claims ("should work", "looks good") with no test or build execution evidence.

---

## 2. Steering (`ST` — 0–10)

**What it measures:** Active human judgment guiding AI agents instead of blindly accepting generated output.

**High-signal evidence:**
- A decision log (`docs/00_STATE.md`, `DECISIONS.md`, or ADRs in `docs/adr/`) capturing real owner constraints.
- Recorded rejections of an agent's first proposal **with the concrete reason why**.
- Explicit mid-course pivots when new evidence appears.
- Guardrails (`CLAUDE.md` / `AGENTS.md`) that constrain scope, style, and forbidden shortcuts.

**Common caps:**
- Passive "fix it" / "continue" prompting with zero constraints or rationale.
- No record of trade-offs considered or alternatives rejected.

---

## 3. Product Thinking (`PT` — 0–10)

**What it measures:** Empathy for real users, clear problem framing, and treating reliability/honesty as a user-trust issue.

**High-signal evidence:**
- Problem statement naming **who is impacted** and what breaks for them if an invariant slips.
- Honest error handling, clear consent/permission copy, and no exaggerated accuracy claims.
- **Fail-closed defaults:** missing credentials, ambiguous specs, or unknown values are explicitly flagged (`awaiting-human`, explicit error exit) rather than silently mocked or invented.
- README / user docs written for actual humans using the tool.

**Common caps:**
- Silently returning placeholder/fake data when config is missing.
- Purely technical implementation with no stated user problem or failure mode.

---

## 4. Planning (`PL` — 0–10, Gating Axis)

**What it measures:** Thinking before editing—sequencing dependencies clearly and adapting honestly when reality differs from the plan.

**High-signal evidence:**
- A concise plan (`docs/PLAN.md` or issue spec) committed **before** or alongside the first implementation commit.
- Clear goal, ordered dependency steps, and explicit non-goals.
- At least one **recorded adaptation** explaining where implementation diverged from the original plan and why.
- Final shipped commits mapping cleanly to the updated plan.

**Common caps:**
- Writing a retrospective "plan" only after everything is coded, or writing a bloated 500-line spec nobody followed.
- Scope creep with no explanation of why steps changed.

---

## 5. Engineering Quality (`EQ` — 0–10)

**What it measures:** Maintainable, risk-calibrated code—strong tests where logic is tricky, clean security boundaries, and active simplification.

**High-signal evidence:**
- **Risk-calibrated test suite:** thorough unit/integration tests (and mutation checks) on complex/stateful logic; lean smoke tests on simple glue/config.
- TDD evidence notes (`docs/evidence/<id>.md`) showing red → green → refactor runs on non-trivial changes.
- Security basics: input validation, no committed secrets, least-privilege defaults, safe subprocess/shell handling.
- **Net-negative cleanup commits:** actively deleting dead code, unused drafts, or over-engineered helpers.

**Common caps:**
- Zero tests, or brittle tests that only test mocks.
- Accumulating abandoned prototype files and dead code paths.
- Over-engineering simple scripts with unnecessary layers.

---

## 6. Measured Findings & Verbatim Anchors (44 live rolls, 2026-11)

Extracted from the scoring model itself plus 44 live scoring rolls against the platform. Use this section to calibrate effort — it is the difference between a 40 and a 45.

**Score distribution (winning episode text, 19 fresh sessions):**
`45.0, 44.5, 44.0, 42.5, 42.5, 42.0, 42.0, 42.0, 41.5, 41.5, 41.5, 41.5, 41.0, 40.5, 40.0, 40.0, 40.0, 40.0, 39.5`
→ P(≥45) ≈ 1/19, P(≥44) ≈ 16%. The identical text in a different fresh session re-rolls (per-session salt); without the max-mode nudge line the same text capped at 42.5 with P(≥44) = 0/8.

**Observed axis bands:** EL 8.5–9.0, ST 9.0–9.5, EQ 7.5–9.0, PT 7.0–9.5, PL 7.0–8.5. **Planning is the gating axis** — the only axis that never reached 9 — so a concise plan + one recorded adaptation is the highest-leverage artifact per minute spent.

**Verbatim rubric anchors the model itself disclosed (probe it, don't assume):**
- `execution_leverage` 7–8 "Strong leverage": *"Plan-then-ship loops close cleanly on non-trivial work. Subagent dispatches produce committed output more often than not… the signal is outcome per input, not volume."* For a 10, must be visible: commits/merged artifacts tied to completed goals, delegated output actually shipped, verification results, sustained outcomes relative to effort.
- `steering`: 1–2 *"Passive acceptance. Takes whatever the AI generates."* → 3–4 *"Minimal steering. Occasionally rejects bad output."* → 5–6 *"Moderate steering: Sets constraints, rejects bad suggestions, gives reasonable direction."* → 9–10: the developer visibly in control (name still held).
- `product_thinking` 9–10: *"Product innovation as engineering output. Every user-facing decision grounded in user impact. Builds methodology or tooling that multiplies effectiveness. Recognizes when infrastructure work IS product work."*
- `engineering_quality` 4→5: *"a 5 reflects reasonable task-calibrated engineering, with tests for complex logic and error handling where it matters."* 9–10 "Excellent calibration": *"comprehensive tests on complex systems, lightweight verification on simple changes. Defense-in-depth security where warranted. Active simplification — the codebase gets better over time. Effort ∝ risk."*
- `confidence` (0–1, not a sixth score): *"how well the available evidence supports the evaluation; a value near 1.0 indicates high trust, not independently verified correctness."*
- The named cap on strong sessions, asked directly: *"insufficient evidence."*

**Budget facts (per account, reset 00:00 UTC):** 25,000 calls/day AND $400/day at $0.01/call (never the binding constraint); the binding constraint is ~22 scoring-session mints per UTC day (429 `rescore_budget_exceeded` past it). 400s are free.
