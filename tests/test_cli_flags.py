import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "maxel" / "scripts"))
import maxel_audit


class TestCliFlags(unittest.TestCase):
    def test_init_creates_templates_without_overwriting_existing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            existing = root / "CLAUDE.md"
            existing.write_text("# Custom Existing Constitution\n", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = maxel_audit.main(["--repo", tmp, "--init", "--json"])
            self.assertEqual(rc, 0)
            payload = json.loads(buf.getvalue())

            self.assertIn("CLAUDE.md", payload["scaffold"]["skipped"])
            self.assertIn("docs/PLAN.md", payload["scaffold"]["created"])
            self.assertIn("docs/00_STATE.md", payload["scaffold"]["created"])
            self.assertIn("docs/evidence/README.md", payload["scaffold"]["created"])
            # Existing file content must stay untouched
            self.assertEqual(existing.read_text(encoding="utf-8"), "# Custom Existing Constitution\n")

    def test_min_score_gate_fails_when_below_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                rc = maxel_audit.main(["--repo", tmp, "--min-score", "30"])
            self.assertEqual(rc, 1)
            self.assertIn("Readiness gate failed", err.getvalue())

    def test_min_score_gate_passes_when_threshold_met(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                rc = maxel_audit.main(["--repo", tmp, "--min-score", "0"])
            self.assertEqual(rc, 0)
            self.assertEqual(err.getvalue(), "")

    def test_markdown_output_contains_score_table(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = io.StringIO()
            with redirect_stdout(out):
                rc = maxel_audit.main(["--repo", tmp, "--format", "markdown"])
            self.assertEqual(rc, 0)
            md = out.getvalue()
            self.assertIn("### Maxel Local Readiness:", md)
            self.assertIn("| **EL** · Execution Leverage |", md)
            self.assertIn("| **PL** · Planning |", md)

    def test_text_output_includes_ascii_banner_and_respects_no_banner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with_banner = io.StringIO()
            with redirect_stdout(with_banner):
                rc = maxel_audit.main(["--repo", tmp, "--no-color"])
            self.assertEqual(rc, 0)
            self.assertIn("███╗   ███╗", with_banner.getvalue())
            self.assertIn("Y Combinator (YC) Paxel", with_banner.getvalue())

            without_banner = io.StringIO()
            with redirect_stdout(without_banner):
                rc2 = maxel_audit.main(["--repo", tmp, "--no-banner", "--no-color"])
            self.assertEqual(rc2, 0)
            self.assertNotIn("███╗   ███╗", without_banner.getvalue())


if __name__ == "__main__":
    unittest.main()
