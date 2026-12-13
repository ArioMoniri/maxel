# Verification Evidence — Local Scorer CLI & Installer

- **Scope:** `skills/maxel/scripts/maxel_audit.py` (`--init`, `--min-score`, `--format markdown|json`, `--scan-sessions`) + `install.sh`
- **Risk level:** High (file creation safety in `--init`, exit-code gating in `--min-score`, installer target routing)

## Test Run Summary
- Command: `python3 -m unittest discover -s tests -v`
- Result: **11 passed, 0 failed** in `0.282s` across 3 test modules:
  - `tests/test_maxel_audit.py` (scoring heuristics, high vs. empty repo, report loading, missing path exit code)
  - `tests/test_cli_flags.py` (`--init` non-overwrite safety, `--min-score` pass/fail exit codes, `--format markdown`)
  - `tests/test_installer.py` (`bash -n install.sh`, multi-harness install wiring, unknown target fail-closed)

## Executed Mutation Checks (3/3 Killed)
1. **M1 (`overwrite_existing_in_init`):** Mutated `if target.exists():` to `if False:` in `scaffold_repo` -> **KILLED** by `test_init_creates_templates_without_overwriting_existing`.
2. **M2 (`invert_min_score_gate`):** Mutated `result["total_score"] < args.min_score` to `>` -> **KILLED** by `test_min_score_gate_fails_when_below_threshold` and `test_min_score_gate_passes_when_threshold_met`.
3. **M3 (`ignore_missing_repo_dir`):** Mutated `if not repo_path.is_dir():` to `if False:` -> **KILLED** by `test_missing_repo_exits_nonzero`.
