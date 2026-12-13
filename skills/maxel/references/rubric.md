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
