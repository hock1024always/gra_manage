import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.harness import catalog


ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "workspace.json").read_text())


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        for path in ["README.md", "AGENTS.md", "CLAUDE.md", "harness.py", "workspace.json"]:
            shutil.copy(ROOT / path, self.root / path)
        for path in ["tools", "knowledge", "templates", "docs", "scenarios"]:
            shutil.copytree(ROOT / path, self.root / path, symlinks=True)
        for path in [".agents", ".claude", ".codex"]:
            (self.root / path).mkdir()
            (self.root / path / "skills").symlink_to((ROOT / path / "skills").readlink())
        for path in ["tests/regression.py", ".github/workflows/public.yml"]:
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / path, self.root / path)

    def test_root_without_initialized_repos(self):
        catalog.validate(self.root, CONFIG)
        result = subprocess.check_output([sys.executable, "harness.py", "route", "OpsSemantica"],
                                         text=True, cwd=self.root)
        self.assertIn("bootstrap --full", result)

    def test_missing_alias(self):
        (self.root / ".codex/skills").unlink()
        with self.assertRaisesRegex(ValueError, "relative link"):
            catalog.validate(self.root, CONFIG)

    def test_missing_source(self):
        (self.root / "tests/regression.py").unlink()
        with self.assertRaisesRegex(ValueError, "broken link"):
            catalog.validate(self.root, CONFIG)

    def test_wrong_skill_name(self):
        path = self.root / "tools/skills/gra-replay/SKILL.md"
        path.write_text(path.read_text().replace("name: gra-replay", "name: another"))
        with self.assertRaisesRegex(ValueError, "invalid name"):
            catalog.validate(self.root, CONFIG)

    def test_new_knowledge_and_scope(self):
        note = self.root / "knowledge/AgentVision/extra.md"
        note.write_text("# Unique test note\n[proof](../../tests/regression.py)\n")
        for name in ("GoMall", "AgentVision"):
            (self.root / name).mkdir()
            output = subprocess.check_output([sys.executable, "../harness.py", "route"],
                                             text=True, cwd=self.root / name)
            self.assertEqual("Unique test note" in output, name == "AgentVision")
            self.assertIn("gra-replay", output)
        found = subprocess.check_output([sys.executable, "harness.py", "search", "unique test"],
                                        text=True, cwd=self.root)
        self.assertIn("AgentVision/extra.md", found)
