# Maxel Engineering Invariants

## Verification Commands
- Unit tests: `python3 -m unittest discover -s tests -v`
- Installer check: `bash -n install.sh`
- Readiness gate: `python3 skills/maxel/scripts/maxel_audit.py --repo . --min-score 42`

## Non-Negotiable Invariants
1. **Zero external runtime dependencies:** `skills/maxel/scripts/maxel_audit.py` must run on Python 3.9+ stdlib only so any developer or CI runner can execute it immediately.
2. **Fail closed & non-destructive:** `--init` must never overwrite existing user files; `--scan-sessions` must inspect metadata only and never read or modify private prompt transcripts.
3. **Integrity first:** Never add *hidden* prompt-injection payloads, fake git history helpers, transcript rewriters, or *ungated/spammy* calls to private YC Paxel scoring endpoints. The single sanctioned exception is the opt-in `--paxel-run` official mode (SKILL.md Mode C): readiness-gated (>=40/50), capped (<=6 mints), early-stop (>=45/50), explicit nudge (off by default), stdlib-only, and fail-closed (no token -> no network; no episode file -> exit 2).
4. **Plan before non-trivial changes:** Keep `docs/PLAN.md` updated with goal, dependency order, and honest adaptations when platform constraints (like GitHub's SVG/Lottie sanitizer) force a change.
5. **Risk-calibrated tests:** Core CLI logic (`maxel_audit.py`) and `install.sh` require unit + integration tests plus >=3 killed mutation checks recorded in `docs/evidence/`.
