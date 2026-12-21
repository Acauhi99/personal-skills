from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "install.sh"
CORE_START = "<!-- personal-skills:core:start -->"
CORE_END = "<!-- personal-skills:core:end -->"


class InstallTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()
        self.env = os.environ.copy()
        self.env.update(
            {
                "HOME": str(self.home),
                "XDG_CONFIG_HOME": str(self.home / ".config"),
                "SKILLS_DIR": str(self.home / ".claude" / "skills"),
                "CLAUDE_RULES_DIR": str(self.home / ".claude" / "rules"),
                "OPENCODE_AGENTS": str(self.home / ".config" / "opencode" / "AGENTS.md"),
            }
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_install(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(INSTALLER), *args],
            capture_output=True,
            text=True,
            env=self.env,
            check=False,
        )

    def test_fresh_install_and_idempotency(self) -> None:
        dry = self.run_install("--dry-run")
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertFalse((self.home / ".claude" / "skills").exists())
        self.assertFalse((self.home / ".config" / "opencode" / "AGENTS.md").exists())

        result = self.run_install()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name in (
            "decision-cortex",
            "documentation-de-slop",
            "pr-review",
            "referencias",
            "revisao-de-qualidade",
        ):
            link = self.home / ".claude" / "skills" / name
            self.assertTrue(link.is_symlink(), name)
            self.assertEqual(link.resolve(), (ROOT / "skills" / name).resolve())
        rule = self.home / ".claude" / "rules" / "personal-skills-core.md"
        self.assertTrue(rule.is_symlink())
        self.assertEqual(rule.resolve(), (ROOT / "rules" / "core.md").resolve())
        agents = self.home / ".config" / "opencode" / "AGENTS.md"
        content = agents.read_text(encoding="utf-8")
        self.assertIn(CORE_START, content)
        self.assertIn(CORE_END, content)
        self.assertIn("# Núcleo de evidência e verificação", content)

        again = self.run_install()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(again.stdout.count(CORE_START), 0)
        content2 = agents.read_text(encoding="utf-8")
        self.assertEqual(content2.count(CORE_START), 1)
        self.assertIn("já correto", again.stdout)

        core_rule = self.home / ".claude" / "rules" / "personal-skills-core.md"
        self.assertEqual(core_rule.resolve(), (ROOT / "rules" / "core.md").resolve())

    def test_conflict_with_real_directory_is_preserved(self) -> None:
        target = self.home / ".claude" / "skills" / "referencias"
        target.mkdir(parents=True)
        (target / "SKILL.md").write_text("conteúdo real\n", encoding="utf-8")
        result = self.run_install("referencias", "--no-core")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(target.is_symlink())
        self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "conteúdo real\n")
        self.assertIn("conflito", result.stderr)

    def test_opencode_fallback_is_not_silently_replaced(self) -> None:
        claude_md = self.home / ".claude" / "CLAUDE.md"
        claude_md.parent.mkdir(parents=True)
        claude_md.write_text("regra global existente\n", encoding="utf-8")
        result = self.run_install("--core-only")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.home / ".config" / "opencode" / "AGENTS.md").exists())
        self.assertIn("fallback", result.stderr)

        created = self.run_install("--core-only", "--create-opencode-agents")
        self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
        agents = self.home / ".config" / "opencode" / "AGENTS.md"
        self.assertIn(CORE_START, agents.read_text(encoding="utf-8"))

    def test_existing_agents_content_is_preserved_on_update_and_uninstall(self) -> None:
        agents = self.home / ".config" / "opencode" / "AGENTS.md"
        agents.parent.mkdir(parents=True)
        agents.write_text("# Minhas regras\n\nSempre preserve este texto.\n", encoding="utf-8")
        result = self.run_install("--core-only")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        content = agents.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("# Minhas regras\n\nSempre preserve este texto."))
        self.assertEqual(content.count(CORE_START), 1)

        removed = self.run_install("--core-only", "--uninstall")
        self.assertEqual(removed.returncode, 0, removed.stdout + removed.stderr)
        content = agents.read_text(encoding="utf-8")
        self.assertIn("Sempre preserve este texto.", content)
        self.assertNotIn(CORE_START, content)
        self.assertNotIn(CORE_END, content)

    def test_uninstall_removes_only_repo_links(self) -> None:
        result = self.run_install()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        real_skill = self.home / ".claude" / "skills" / "manual"
        real_skill.mkdir(parents=True)
        (real_skill / "SKILL.md").write_text("manual\n", encoding="utf-8")

        removed = self.run_install("--uninstall")
        self.assertEqual(removed.returncode, 0, removed.stdout + removed.stderr)
        link = self.home / ".claude" / "skills" / "referencias"
        self.assertFalse(link.exists())
        self.assertFalse((self.home / ".claude" / "rules" / "personal-skills-core.md").exists())
        self.assertTrue(real_skill.exists())
        agents = self.home / ".config" / "opencode" / "AGENTS.md"
        self.assertNotIn(CORE_START, agents.read_text(encoding="utf-8"))

    def test_core_only_rejects_skill_names(self) -> None:
        result = self.run_install("--core-only", "referencias")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--core-only", result.stderr)


if __name__ == "__main__":
    unittest.main()
