from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys

sys.path.insert(0, str(ROOT / "scripts"))
import validate_repo  # noqa: E402


class ValidateRepoTests(unittest.TestCase):
    def test_repository_is_valid(self) -> None:
        errors = validate_repo.validate(ROOT)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
