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

    def test_removed_quantity_is_detected_in_any_form(self) -> None:
        cases = {
            "O worker processa 20 jobs.": "20",
            "São 3 tentativas.": "3",
            "O limite é 500.": "500",
            "O timeout é 30s.": "30s",
            "Espere 30s, depois repita.": "30s",
            "O pod usa 512MB.": "512MB",
            "A fila cresce 10x no pico.": "10x",
            "A API v2 expira.": "v2",
            "Requer Python v3.11.": "v3.11",
            "Roda às 1h30.": "1h30",
            "Aceita 10_000 itens.": "10_000",
            "Fixado na 1.2.3.": "1.2.3",
        }
        revised = self.write("b.md", "Texto sem valores.\n")
        for text, token in cases.items():
            with self.subTest(text=text):
                original = self.write("a.md", text + "\n")
                result = run("preserve", str(original), str(revised))
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(f"quantities: {token}\n", result.stdout)

    def test_rewording_around_a_kept_quantity_passes(self) -> None:
        cases = {
            "O timeout de 30s vale aqui.": "O timeout é 30s.",
            "Processa 20 em paralelo.": "Processa 20 jobs em paralelo.",
            "O limite, 500, é fixo.": "O limite é 500.",
        }
        for before, after in cases.items():
            with self.subTest(before=before):
                original = self.write("a.md", before + "\n")
                revised = self.write("b.md", after + "\n")
                result = run("preserve", str(original), str(revised))
                self.assertEqual(result.returncode, 0, result.stdout)

    def test_list_and_heading_numbering_is_not_a_quantity(self) -> None:
        original = self.write(
            "a.md", "## 1. Preparar\n\n1. Instale.\n2) Configure.\n> 3. Rode.\n"
        )
        revised = self.write("b.md", "## Preparar\n\n- Instale, configure e rode.\n")
        result = run("preserve", str(original), str(revised))
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_removed_url_needs_only_one_allowance(self) -> None:
        url = "https://example.com/pages/42"
        original = self.write("a.md", f"Veja {url}\n")
        revised = self.write("b.md", "Sem link.\n")
        result = run("preserve", str(original), str(revised), "--allow-dropped", url)
        self.assertEqual(result.returncode, 0, result.stdout)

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
