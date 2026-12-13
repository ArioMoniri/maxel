import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
INSTALLER = REPO_ROOT / "install.sh"


class TestInstaller(unittest.TestCase):
    def test_installer_syntax_is_valid(self) -> None:
        res = subprocess.run(["bash", "-n", str(INSTALLER)], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_project_install_all_wires_every_harness(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                [str(INSTALLER), "--target", "all", "--project", tmp],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            root = Path(tmp)
            self.assertTrue((root / ".agents" / "skills" / "maxel" / "SKILL.md").is_file())
            self.assertTrue((root / ".agents" / "skills" / "maxel" / "scripts" / "maxel_audit.py").is_file())
            self.assertTrue((root / ".claude" / "skills" / "maxel" / "SKILL.md").is_file())
            self.assertTrue((root / ".cursor" / "rules" / "maxel.mdc").is_file())

    def test_unknown_target_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                [str(INSTALLER), "--target", "unknown-agent", "--project", tmp],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 2)


if __name__ == "__main__":
    unittest.main()
