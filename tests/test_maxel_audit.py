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


if __name__ == "__main__":
    unittest.main()
