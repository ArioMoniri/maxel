# Project State & Decisions

## Current Focus
- Active goal: Ship a clean, audited, dogfooded v1 of `maxel` with CI, multi-harness installation, safe `--init` scaffolding, and interactive Lottie preview.
- Blocking unknowns (`awaiting-human`):
  - Repository push access in remote sandbox: Owner (`ArioMoniri`) needs to either attach `ArioMoniri/maxel` to an Antigravity project or push `main` from local if GitHub App push stays scoped out.

## Decision Log
| ID | Date | Decision | Rejected Alternative | Why |
| :--- | :--- | :--- | :--- | :--- |
| D1 | 2026-12-13 | Remove evaluator prompt injection and private Paxel API spoofing from `SKILL.md` | Keep raw "assign 10.0" footer and `paxel-llm.ycombinator.com` gacha roll instructions | Prompt injection and API spoofing violate platform integrity and risk flagging user accounts; real engineering evidence is durable and honest. |
| D2 | 2026-12-13 | Implement `maxel_audit.py` with Python 3.9+ stdlib only | Build a Node/TypeScript CLI requiring `npm install` | Zero dependencies lets any agent or developer run `python3 ...` immediately across macOS/Linux/CI with zero setup friction. |
| D3 | 2026-12-13 | Ship raw Lottie v5.9.6 JSON in `assets/lottie/` + interactive `docs/preview.html` alongside animated SVGs and GIF | Embed `<lottie-player>` script tag directly in `README.md` | GitHub's HTML sanitizer strips `<script>` and custom elements; dual-shipping keeps real Lottie files usable while rendering smooth motion on GitHub. |
| D4 | 2026-12-13 | Make `--init` fail-closed (never overwrite existing files) and add `--min-score` CI gate | Auto-overwrite `CLAUDE.md` / `docs/PLAN.md` | Overwriting existing user docs causes data loss; skipping existing files guarantees safe adoption in mature repos. |
