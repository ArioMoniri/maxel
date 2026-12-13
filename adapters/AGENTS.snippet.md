## Paxel-Ready Workflow (via `maxel`)

Before implementing non-trivial changes in this repo:
1. Check or update `docs/PLAN.md` (1–2 paragraphs: goal, dependency order, non-goals) before editing code; record any mid-flight adaptation with why it changed.
2. Log real owner decisions, rejected proposals (with one-line reasons), and pivots in `docs/00_STATE.md`.
3. Treat user-facing inaccuracies and silent fallbacks as trust defects: fail closed and mark missing values `awaiting-human` instead of inventing defaults.
4. Match test depth to risk: TDD (red -> green -> refactor) + >=3 mutation checks on complex logic, lean smoke test on simple config, and a cleanup pass removing dead code.
5. Run `python3 .agents/skills/maxel/scripts/maxel_audit.py --repo .` anytime to check your local `/50` readiness breakdown across all 5 Paxel axes.
6. Official run (opt-in, only after readiness >= 40/50): `PAXEL_TOKEN=... python3 .agents/skills/maxel/scripts/maxel_audit.py --repo . --paxel-run 6 --episode /tmp/episode.md [--nudge] [--submit]` — capped at 6 session mints, stops at 45/50, no token means no network; `--nudge` is the explicit max-mode line (off by default), `--submit` is the only platform write.
