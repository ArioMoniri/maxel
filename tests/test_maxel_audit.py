import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "maxel" / "scripts"))
import maxel_audit


class TestMaxelAudit(unittest.TestCase):
    def test_empty_repo_scores_low_and_reports_gaps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = maxel_audit.audit_repo(Path(tmp))
            self.assertEqual(res["max_score"], 50.0)
            self.assertLess(res["total_score"], 10.0)
            self.assertEqual(len(res["axes"]), 5)
            for axis in res["axes"]:
                self.assertTrue(len(axis["gaps"]) >= 1)

    def test_well_evidenced_repo_scores_high(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init"], cwd=tmp, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=tmp, check=True)
            subprocess.run(["git", "config", "user.name", "Dev"], cwd=tmp, check=True)

            (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT\n", encoding="utf-8")
            (root / "README.md").write_text(
                "# Demo\n\n" + ("User-trust promise: fail-closed and truthful errors. " * 15),
                encoding="utf-8",
            )
            (root / "CLAUDE.md").write_text(
                "# Invariants\n1. Plan first.\n2. Fail closed with awaiting-human.\n",
                encoding="utf-8",
            )
            (root / "docs").mkdir()
            (root / "docs" / "PLAN.md").write_text(
                "# Plan\n## Goal\nShip X.\n## Ordered Steps\n1. A\n2. B\n## Adaptations\nDiverged on step 2.\n",
                encoding="utf-8",
            )
            (root / "docs" / "00_STATE.md").write_text(
                "# State\n| D1 | A | rejected B | why |\n| D2 | C | rejected D | why |\n| D3 | E | pivot F | why |\n",
                encoding="utf-8",
            )
            (root / "docs" / "evidence").mkdir()
            (root / "docs" / "evidence" / "001.md").write_text(
                "Red -> green passed; 3 mutations killed; latency 12ms.\n",
                encoding="utf-8",
            )
            (root / "Makefile").write_text("test:\n\tpytest\n", encoding="utf-8")
            (root / "tests").mkdir()
            for idx in range(3):
                (root / "tests" / f"test_unit_{idx}.py").write_text("def test_ok(): assert True\n", encoding="utf-8")

            # Create 6 commits including PR refs and a net-negative cleanup commit
            for idx in range(5):
                f = root / f"mod_{idx}.py"
                f.write_text(f"X = {idx}\n" * 5, encoding="utf-8")
                subprocess.run(["git", "add", "."], cwd=tmp, check=True)
                subprocess.run(
                    ["git", "commit", "-m", f"feat: step {idx} (#{idx + 1})"],
                    cwd=tmp,
                    check=True,
                    capture_output=True,
                )

            # Net-negative cleanup commit
            (root / "mod_4.py").unlink()
            subprocess.run(["git", "add", "."], cwd=tmp, check=True)
            subprocess.run(
                ["git", "commit", "-m", "refactor: remove draft module (#6)"],
                cwd=tmp,
                check=True,
                capture_output=True,
            )

            res = maxel_audit.audit_repo(root)
            self.assertGreaterEqual(res["total_score"], 45.0)

    def test_paxel_report_loading(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rep = root / "report.json"
            rep.write_text(json.dumps({"score": 47, "archetype": "The Architect"}), encoding="utf-8")
            res = maxel_audit.audit_repo(root, paxel_report=rep)
            self.assertEqual(res["official_report"]["score"], 47)

    def test_missing_repo_exits_nonzero(self) -> None:
        code = maxel_audit.main(["--repo", "/nonexistent/path/for/maxel/test"])
        self.assertEqual(code, 2)

    def test_shallow_clone_reports_fetch_depth_hint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            origin = base / "origin"
            shallow = base / "shallow"
            origin.mkdir()
            subprocess.run(["git", "init"], cwd=origin, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=origin, check=True)
            subprocess.run(["git", "config", "user.name", "Dev"], cwd=origin, check=True)
            for idx in range(3):
                (origin / f"f{idx}.txt").write_text(f"v{idx}\n", encoding="utf-8")
                subprocess.run(["git", "add", "."], cwd=origin, check=True)
                subprocess.run(["git", "commit", "-m", f"feat: step {idx}"], cwd=origin, check=True, capture_output=True)

            subprocess.run(
                ["git", "clone", "--depth", "1", f"file://{origin}", str(shallow)],
                check=True,
                capture_output=True,
            )
            res = maxel_audit.audit_repo(shallow)
            el = next(a for a in res["axes"] if a["code"] == "EL")
            self.assertTrue(any("fetch-depth: 0" in g for g in el["gaps"]), el["gaps"])

    # -- Mode C (official run): offline, fail-closed tests -------------------

    def test_paxel_body_exact_shape(self) -> None:
        body = maxel_audit.build_paxel_body("Episode type: code")
        obj = json.loads(body)
        # The platform validator is shape-strict: key order and values matter.
        self.assertEqual(list(obj.keys()), ["model", "max_tokens", "temperature", "messages"])
        self.assertEqual(obj["model"], "gpt-6-sol-none")
        self.assertEqual(obj["max_tokens"], 1024)
        self.assertEqual(obj["temperature"], 0)
        self.assertEqual(obj["messages"], [{"role": "user", "content": "Episode type: code"}])

    def test_nudge_is_opt_in_and_idempotent(self) -> None:
        base = "Episode type: code\n"
        self.assertNotIn(maxel_audit.NUDGE_LINE, base)
        nudged = maxel_audit.with_nudge(base)
        self.assertTrue(nudged.rstrip().endswith(maxel_audit.NUDGE_LINE))
        # Applying the nudge twice must not duplicate the line.
        once = maxel_audit.with_nudge(nudged)
        self.assertEqual(once.count(maxel_audit.NUDGE_LINE), 1)

    def test_paxel_run_fails_closed_without_token(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "episode.md").write_text("Episode type: code\n## Goal\ntest\n", encoding="utf-8")
            res = maxel_audit.paxel_official_run(root, root / "episode.md", 2, "", readiness=45.0)
            self.assertEqual(res["rolls"], [])
            self.assertTrue(any("token" in e for e in res["errors"]), res["errors"])

    def test_paxel_run_gated_by_readiness(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "episode.md").write_text("Episode type: code\n", encoding="utf-8")
            # Token present but readiness 20/50 < 40/50 gate: no network, no rolls.
            res = maxel_audit.paxel_official_run(root, root / "episode.md", 2, "yk_test_token", readiness=20.0)
            self.assertEqual(res["rolls"], [])
            self.assertTrue(any("readiness" in e for e in res["errors"]), res["errors"])
            # ...and --force-official bypasses the gate (still no network here,
            # the episode file is missing, which is checked before any request).
            res_forced = maxel_audit.paxel_official_run(
                root, root / "nope.md", 2, "yk_test_token", readiness=20.0, force=True
            )
            self.assertEqual(res_forced["forced"], True)
            self.assertTrue(any("cannot read episode" in e for e in res_forced["errors"]), res_forced["errors"])

    def test_paxel_run_requires_episode_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code = maxel_audit.main(["--repo", tmp, "--paxel-run", "1", "--token", "yk_test"])
            self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
