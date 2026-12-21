from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "documentation-de-slop" / "scripts" / "verify_doc.py"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class VerifyDocPreserveTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self, name: str, content: str) -> Path:
        path = self.dir / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_missing_quantity_fails_until_allowed(self) -> None:
        original = self.write("a.md", "O timeout é 30s e o comando é `run --force`.\n")
        revised = self.write("b.md", "O comando é `run --force`.\n")
        result = run("preserve", str(original), str(revised))
        self.assertEqual(result.returncode, 1)
        self.assertIn("30s", result.stdout)
        allowed = run("preserve", str(original), str(revised), "--allow-dropped", "30s")
        self.assertEqual(allowed.returncode, 0, allowed.stdout + allowed.stderr)

    def test_code_removal_is_warning_unless_strict(self) -> None:
        original = self.write("a.md", "Use `--force` para substituir.\n")
        revised = self.write("b.md", "Use a opção para substituir.\n")
        normal = run("preserve", str(original), str(revised))
        self.assertEqual(normal.returncode, 0)
        self.assertIn("aviso", normal.stdout)
        strict = run("preserve", str(original), str(revised), "--strict-code")
        self.assertEqual(strict.returncode, 1)

    def test_normative_and_url_are_errors(self) -> None:
        original = self.write("a.md", "O campo MUST ser único: https://example.com/doc\n")
        revised = self.write("b.md", "O campo precisa ser único.\n")
        result = run("preserve", str(original), str(revised))
        self.assertEqual(result.returncode, 1)
        self.assertIn("normative: must", result.stdout)
        self.assertIn("https://example.com/doc", result.stdout)


class VerifyDocRefsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_local_links_and_path_refs(self) -> None:
        target = self.dir / "src" / "app.py"
        target.parent.mkdir(parents=True)
        target.write_text("linha 1\nlinha 2\n", encoding="utf-8")
        (self.dir / "guia.md").write_text(
            "Veja [arquivo](src/app.py) e `src/app.py:2`.\n", encoding="utf-8"
        )
        ok = run("refs", str(self.dir / "guia.md"), "--path-refs", "--root", str(self.dir))
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

        (self.dir / "guia.md").write_text(
            "Veja [sumiu](src/nao-existe.py) e `src/app.py:99`.\n", encoding="utf-8"
        )
        bad = run("refs", str(self.dir / "guia.md"), "--path-refs", "--root", str(self.dir))
        self.assertEqual(bad.returncode, 1)
        self.assertIn("src/nao-existe.py", bad.stdout)
        self.assertIn("src/app.py:99", bad.stdout)


if __name__ == "__main__":
    unittest.main()
