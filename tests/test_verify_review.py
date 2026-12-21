from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "skills" / "pr-review" / "scripts"
import sys

sys.path.insert(0, str(SCRIPT_DIR))
import verify_review as vr  # noqa: E402

DIFF = """diff --git a/src/app.py b/src/app.py
index 1111111..2222222 100644
--- a/src/app.py
+++ b/src/app.py
@@ -1,4 +1,5 @@
 import os
-old = 1
+new = 2
 def run():
-    return old
+    return new
+    # comentario
"""

HEAD = "0123456789abcdef0123456789abcdef01234567"


def base_ledger() -> dict:
    return {
        "schema_version": 1,
        "repository": "owner/repo",
        "pr": 7,
        "head_sha": HEAD,
        "base_ref": "main",
        "reviewer_login": "revisor",
        "self_pr": False,
        "card": None,
        "scope": [
            {"item": "mudar valor", "status": "met", "evidence": "diff: src/app.py:2"}
        ],
        "findings": [
            {
                "id": "F1",
                "status": "keep",
                "path": "src/app.py",
                "line": 3,
                "side": "RIGHT",
                "body": "O novo valor muda o contrato.",
                "evidence": [
                    {"kind": "diff", "locator": "src/app.py:3", "detail": ""}
                ],
                "red_team": {
                    "attack": "O valor já era usado antes?",
                    "resolution": "Não; o diff altera a atribuição.",
                },
            }
        ],
        "tests": [
            {
                "behavior": "run usa new",
                "success": "teste de sucesso",
                "failure": "teste de falha",
                "gap": "",
            }
        ],
        "preview": {"shown": False, "head_sha": "", "approved": False},
        "publication": {
            "action": "approve",
            "general_body": vr.GENERAL_BODY,
            "comment_ids": ["F1"],
        },
    }


class VerifyReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.diff_files = vr.parse_diff(DIFF)
        self.root = ROOT

    def validate(self, ledger: dict, **kwargs) -> list[str]:
        options = {
            "root": self.root,
            "diff_files": self.diff_files,
            "require_approval": False,
            "current_head": None,
        }
        options.update(kwargs)
        return vr.validate_ledger(ledger, **options)

    def test_valid_draft_passes(self) -> None:
        self.assertEqual(self.validate(base_ledger()), [])

    def test_line_outside_diff_fails(self) -> None:
        ledger = base_ledger()
        ledger["findings"][0]["line"] = 99
        errors = self.validate(ledger)
        self.assertTrue(any("não está nos hunks" in err or "não está no diff" in err for err in errors))

    def test_dropped_finding_cannot_keep_body(self) -> None:
        ledger = base_ledger()
        ledger["findings"][0]["status"] = "dropped"
        ledger["findings"][0]["body"] = ""
        ledger["findings"][0]["evidence"] = []
        ledger["publication"] = {"action": "approve", "general_body": "", "comment_ids": []}
        self.assertEqual(self.validate(ledger), [])
        ledger["findings"][0]["body"] = "ainda comentando"
        self.assertTrue(any("não pode ter body" in err for err in self.validate(ledger)))

    def test_publication_ids_must_match_actionable(self) -> None:
        ledger = base_ledger()
        ledger["publication"]["comment_ids"] = []
        self.assertTrue(any("comment_ids" in err for err in self.validate(ledger)))

    def test_self_pr_policy(self) -> None:
        ledger = base_ledger()
        ledger["self_pr"] = True
        ledger["publication"]["action"] = "approve"
        self.assertTrue(any("publication.action" in err for err in self.validate(ledger)))
        ledger["publication"]["action"] = "comment"
        self.assertEqual(self.validate(ledger), [])

    def test_evidence_requires_context(self) -> None:
        ledger = base_ledger()
        ledger["findings"][0]["evidence"] = [
            {"kind": "official-doc", "locator": "https://example.com/doc", "detail": ""}
        ]
        self.assertTrue(any("official-doc" in err for err in self.validate(ledger)))
        ledger = base_ledger()
        ledger["findings"][0]["evidence"] = [
            {"kind": "observed-data", "locator": "consulta", "detail": "resultado 10"}
        ]
        self.assertTrue(any("observed-data" in err for err in self.validate(ledger)))

    def test_publish_requires_approval_bound_to_current_head(self) -> None:
        ledger = base_ledger()
        errors = self.validate(ledger, require_approval=True, current_head=HEAD)
        self.assertTrue(any("preview.approved" in err for err in errors))

        ledger["preview"] = {"shown": True, "head_sha": HEAD, "approved": True}
        self.assertEqual(
            self.validate(ledger, require_approval=True, current_head=HEAD), []
        )

        new_head = "abcdefabcdefabcdefabcdefabcdefabcdefabcd"
        errors = self.validate(ledger, require_approval=True, current_head=new_head)
        self.assertTrue(any("mudou desde a prévia" in err for err in errors))

    def test_review_finding_cannot_reference_non_diff_file(self) -> None:
        ledger = base_ledger()
        ledger["findings"][0]["path"] = "src/outro.py"
        errors = self.validate(ledger)
        self.assertTrue(any("não está no diff" in err for err in errors))

    def test_cli_check_publish_and_preview(self) -> None:
        script = SCRIPT_DIR / "verify_review.py"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            diff = folder / "pr.diff"
            diff.write_text(DIFF, encoding="utf-8")
            ledger_path = folder / "ledger.json"
            ledger = base_ledger()
            ledger_path.write_text(json.dumps(ledger), encoding="utf-8")

            check = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "check",
                    str(ledger_path),
                    "--diff",
                    str(diff),
                    "--root",
                    str(self.root),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

            publish_denied = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "publish",
                    str(ledger_path),
                    "--diff",
                    str(diff),
                    "--current-head",
                    HEAD,
                    "--root",
                    str(self.root),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(publish_denied.returncode, 1)
            self.assertIn("preview.approved", publish_denied.stderr)

            ledger["preview"] = {"shown": True, "head_sha": HEAD, "approved": True}
            ledger_path.write_text(json.dumps(ledger), encoding="utf-8")
            publish_ok = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "publish",
                    str(ledger_path),
                    "--diff",
                    str(diff),
                    "--current-head",
                    HEAD,
                    "--root",
                    str(self.root),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(publish_ok.returncode, 0, publish_ok.stdout + publish_ok.stderr)

            preview = subprocess.run(
                [sys.executable, str(script), "preview", str(ledger_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(preview.returncode, 0, preview.stdout + preview.stderr)
            self.assertIn("Prévia da revisão", preview.stdout)
            self.assertIn("F1", preview.stdout)


if __name__ == "__main__":
    unittest.main()
