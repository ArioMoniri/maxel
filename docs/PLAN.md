# Implementation Plan — `maxel` v1

## Goal & User Trust
Build a lightweight, open-source Agent Skill + local 5-axis readiness CLI (`maxel`) so developers using Claude Code, Codex, Cursor, Antigravity, or OpenCode can legitimately improve their repository hygiene and live agent workflows before running YC Paxel. If `maxel` ever modified private transcripts, overwrote existing repo docs, or injected evaluator prompts, it would directly harm users' trust and put their Paxel/YC standing at risk—so every feature fails closed and stays strictly honest.

## Ordered Steps
1. Audit the original skill draft and remove unsafe or corrupted parts (prompt injection, API spoofing, garbled template bullets).
2. Package `skills/maxel/SKILL.md`, rubric/template references, harness adapters (`adapters/cursor/maxel.mdc`, `adapters/AGENTS.snippet.md`), and `install.sh`.
3. Build zero-dependency `skills/maxel/scripts/maxel_audit.py` with local `/50` scoring, `--scan-sessions` privacy inventory, `--init` safe scaffolding, `--format markdown|json`, and `--min-score` CI gating.
4. Add animated README assets (raw Lottie JSON + GitHub-compatible animated SVGs + terminal GIF + interactive `docs/preview.html`) and CI workflow.
5. Verify with unit/installer tests and mutation checks, then trim any dead code.

## Non-Goals
- No automated submission or API spoofing against `paxel-llm.ycombinator.com`.
- No modification of historical local coding-agent logs.

## Adaptations
- **2026-12-13 (GitHub Lottie Sanitization):** Original goal asked for Lottie elements directly in `README.md`. GitHub strips `<script>` and `<lottie-player>` tags in Markdown, so we adapted by shipping valid Lottie v5.9.6 JSON animations in `assets/lottie/` + an interactive `docs/preview.html` player, paired with matching animated SVGs (dark/light `<picture>`) and an animated GIF so the GitHub README animates natively everywhere.
- **2026-12-13 (CI Shallow Clone & Trim-Path Lottie Upgrade):** First CI run scored `41.0/50.0` because `actions/checkout@v4` defaults to `fetch-depth: 1`, hiding commit history. Fixed CI with `fetch-depth: 0`, added shallow-clone guidance to `maxel_audit.py`, and upgraded all brand marks & 60fps Lottie JSONs to Trim-Path strokes + geometric vector `M` paths verified in headless browser QA.
