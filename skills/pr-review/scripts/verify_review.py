#!/usr/bin/env python3
"""Gate local para revisão de pull request.

O ledger JSON organiza achados, evidências, ataque adversarial, cobertura de
testes, prévia e política de envio. Este script não acessa nem publica no
GitHub: ele valida o ledger, confere linhas contra um diff unificado e exige
que a autorização esteja vinculada ao commit atual do PR.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ACTIONABLE = {"keep", "rewritten"}
FINDING_STATUSES = {"keep", "rewritten", "dropped"}
SIDES = {"LEFT", "RIGHT"}
EVIDENCE_KINDS = {
    "diff",
    "local",
    "link",
    "record",
    "observed-data",
    "official-doc",
}
GENERAL_BODY = "Mais detalhes nos comentários."
HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
LOCATOR_RE = re.compile(r"^(.+?):(\d+)(?:-(\d+))?$")


class LedgerError(Exception):
    pass


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise LedgerError(f"não foi possível ler {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise LedgerError(f"JSON inválido em {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise LedgerError("o ledger deve ser um objeto JSON")
    return data


def parse_diff(text: str) -> dict[str, dict[str, set[int]]]:
    files: dict[str, dict[str, set[int]]] = {}
    current: str | None = None
    old_line = new_line = 0
    in_hunk = False
    for raw in text.splitlines():
        header = re.match(r"^diff --git a/.+ b/(.+)$", raw)
        if header:
            current = header.group(1)
            files.setdefault(current, {"LEFT": set(), "RIGHT": set()})
            in_hunk = False
            continue
        if raw.startswith("+++ b/"):
            candidate = raw[6:].strip()
            if candidate != "/dev/null":
                current = candidate
                files.setdefault(current, {"LEFT": set(), "RIGHT": set()})
            continue
        if raw.startswith("--- "):
            continue
        hunk = HUNK_RE.match(raw)
        if hunk:
            if current is None:
                continue
            old_line = int(hunk.group(1))
            new_line = int(hunk.group(3))
            in_hunk = True
            continue
        if not in_hunk or current is None:
            continue
        marker = raw[:1]
        if marker == "+":
            files[current]["RIGHT"].add(new_line)
            new_line += 1
        elif marker == "-":
            files[current]["LEFT"].add(old_line)
            old_line += 1
        elif marker == " ":
            files[current]["LEFT"].add(old_line)
            files[current]["RIGHT"].add(new_line)
            old_line += 1
            new_line += 1
        elif marker == "\\":
            continue
        elif raw == "":
            continue
        else:
            in_hunk = False
    return files


def line_count(path: Path) -> int:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            return sum(1 for _ in handle)
    except OSError:
        return 0


def validate_locator(locator: str) -> tuple[str, int, int] | None:
    match = LOCATOR_RE.match(locator.strip())
    if not match:
        return None
    path, start, end = match.groups()
    start_i = int(start)
    end_i = int(end or start)
    if start_i < 1 or end_i < start_i:
        return None
    return path, start_i, end_i


def validate_evidence(
    evidence: object,
    *,
    index: int,
    root: Path,
    diff_files: dict[str, dict[str, set[int]]],
    errors: list[str],
) -> None:
    prefix = f"findings[{index}].evidence"
    if not isinstance(evidence, dict):
        errors.append(f"{prefix}: cada evidência deve ser um objeto")
        return
    kind = evidence.get("kind")
    locator = evidence.get("locator")
    detail = evidence.get("detail", "")
    if kind not in EVIDENCE_KINDS:
        errors.append(f"{prefix}: kind inválido: {kind!r}")
        return
    if not isinstance(locator, str) or not locator.strip():
        errors.append(f"{prefix}: locator ausente para kind={kind}")
        return
    if not isinstance(detail, str):
        errors.append(f"{prefix}: detail deve ser string")
        return

    if kind in {"local", "diff"}:
        parsed = validate_locator(locator)
        if parsed is None:
            errors.append(f"{prefix}: locator {kind} deve ser caminho:linha[-linha]")
            return
        rel_path, start, end = parsed
        if kind == "local":
            target = Path(rel_path)
            if not target.is_absolute():
                target = root / target
            if not target.exists():
                errors.append(f"{prefix}: arquivo local não encontrado: {rel_path}")
            elif end > line_count(target):
                errors.append(f"{prefix}: linha {locator} excede o arquivo {rel_path}")
        else:
            if rel_path not in diff_files:
                errors.append(f"{prefix}: arquivo não está no diff: {rel_path}")
            else:
                lines = diff_files[rel_path]["LEFT"] | diff_files[rel_path]["RIGHT"]
                if not any(line in lines for line in range(start, end + 1)):
                    errors.append(f"{prefix}: linha {locator} não está em nenhum hunk do diff")
    elif kind in {"link", "official-doc"}:
        if not re.match(r"^https?://\S+$", locator.strip()):
            errors.append(f"{prefix}: {kind} exige URL http(s) em locator")
        if kind == "official-doc" and len(detail.strip()) < 8:
            errors.append(
                f"{prefix}: official-doc exige detail com título/seção e versão ou data"
            )
    elif kind == "record":
        if len(detail.strip()) < 8:
            errors.append(f"{prefix}: record exige detail com identificador, data ou autor")
    elif kind == "observed-data":
        lowered = detail.casefold()
        has_resource = "recurso" in lowered or "resource" in lowered
        has_window = "janela" in lowered or "window" in lowered or "período" in lowered
        if not (has_resource and has_window):
            errors.append(
                f"{prefix}: observed-data exige detail com recurso e janela/período"
            )


def validate_policy(ledger: dict, errors: list[str]) -> list[str]:
    findings = ledger.get("findings")
    if not isinstance(findings, list):
        errors.append("findings deve ser uma lista")
        return []
    actionable_ids: list[str] = []
    for idx, finding in enumerate(findings):
        if not isinstance(finding, dict):
            errors.append(f"findings[{idx}] deve ser um objeto")
            continue
        fid = finding.get("id")
        if not isinstance(fid, str) or not fid.strip():
            errors.append(f"findings[{idx}].id ausente")
            continue
        if finding.get("status") not in FINDING_STATUSES:
            errors.append(f"findings[{idx}].status inválido")
        if finding.get("status") in ACTIONABLE:
            actionable_ids.append(fid)

    self_pr = ledger.get("self_pr")
    if not isinstance(self_pr, bool):
        errors.append("self_pr deve ser booleano")
        self_pr = False
    publication = ledger.get("publication")
    if not isinstance(publication, dict):
        errors.append("publication deve ser um objeto")
        return actionable_ids

    action = publication.get("action")
    general_body = publication.get("general_body")
    comment_ids = publication.get("comment_ids")
    if not isinstance(comment_ids, list) or not all(
        isinstance(item, str) for item in comment_ids
    ):
        errors.append("publication.comment_ids deve ser lista de strings")
        comment_ids = []

    if comment_ids != actionable_ids:
        errors.append(
            "publication.comment_ids deve listar exatamente os achados keep/rewritten: "
            f"esperado {actionable_ids}, recebido {comment_ids}"
        )

    if self_pr:
        expected_action = "comment" if actionable_ids else "none"
    else:
        expected_action = "approve"

    if action != expected_action:
        errors.append(
            f"publication.action deve ser {expected_action!r}, recebido {action!r}"
        )

    expected_body = GENERAL_BODY if actionable_ids and action != "none" else ""
    if general_body != expected_body:
        errors.append(
            f"publication.general_body deve ser {expected_body!r}, recebido {general_body!r}"
        )
    return actionable_ids


def validate_ledger(
    ledger: dict,
    *,
    root: Path,
    diff_files: dict[str, dict[str, set[int]]],
    require_approval: bool,
    current_head: str | None,
) -> list[str]:
    errors: list[str] = []
    if ledger.get("schema_version") != 1:
        errors.append("schema_version deve ser 1")
    for key in ("repository", "pr", "head_sha"):
        if key not in ledger:
            errors.append(f"{key} ausente")
    if not isinstance(ledger.get("repository"), str) or "/" not in str(
        ledger.get("repository", "")
    ):
        errors.append("repository deve estar no formato owner/repo")
    if not isinstance(ledger.get("pr"), int) or isinstance(ledger.get("pr"), bool):
        errors.append("pr deve ser inteiro")
    head_sha = ledger.get("head_sha")
    if not isinstance(head_sha, str) or not re.match(r"^[0-9a-fA-F]{7,40}$", head_sha):
        errors.append("head_sha deve ser um SHA de 7 a 40 caracteres hexadecimais")
    if not isinstance(ledger.get("reviewer_login"), str) or not ledger.get(
        "reviewer_login"
    ):
        errors.append("reviewer_login ausente")
    card = ledger.get("card")
    if card is not None and not isinstance(card, dict):
        errors.append("card deve ser objeto ou null")

    scope = ledger.get("scope")
    if not isinstance(scope, list):
        errors.append("scope deve ser uma lista")
    else:
        allowed_status = {"met", "partial", "missing", "deferred"}
        for idx, item in enumerate(scope):
            if not isinstance(item, dict):
                errors.append(f"scope[{idx}] deve ser um objeto")
                continue
            if item.get("status") not in allowed_status:
                errors.append(f"scope[{idx}].status inválido")
            if not isinstance(item.get("item"), str) or not item["item"].strip():
                errors.append(f"scope[{idx}].item ausente")
            if not isinstance(item.get("evidence"), str):
                errors.append(f"scope[{idx}].evidence deve ser string")

    findings = ledger.get("findings")
    actionable_ids = validate_policy(ledger, errors) if isinstance(findings, list) else []
    if isinstance(findings, list):
        seen_ids: set[str] = set()
        for idx, finding in enumerate(findings):
            if not isinstance(finding, dict):
                continue
            fid = finding.get("id")
            if isinstance(fid, str):
                if fid in seen_ids:
                    errors.append(f"id duplicado: {fid}")
                seen_ids.add(fid)
            status = finding.get("status")
            body = finding.get("body")
            red_team = finding.get("red_team")
            if not isinstance(red_team, dict) or not all(
                isinstance(red_team.get(key), str) and red_team[key].strip()
                for key in ("attack", "resolution")
            ):
                errors.append(f"findings[{idx}].red_team exige attack e resolution")
            if status == "dropped":
                if body not in (None, ""):
                    errors.append(f"findings[{idx}]: achado dropped não pode ter body")
                evidence = finding.get("evidence", [])
                if not isinstance(evidence, list):
                    errors.append(f"findings[{idx}].evidence deve ser lista")
                continue
            if status in ACTIONABLE:
                if not isinstance(body, str) or not body.strip():
                    errors.append(f"findings[{idx}]: achado {status} exige body")
                if not isinstance(finding.get("path"), str) or not finding["path"].strip():
                    errors.append(f"findings[{idx}]: path ausente")
                if not isinstance(finding.get("line"), int) or isinstance(
                    finding.get("line"), bool
                ) or finding["line"] < 1:
                    errors.append(f"findings[{idx}]: line inválido")
                if finding.get("side") not in SIDES:
                    errors.append(f"findings[{idx}]: side deve ser LEFT ou RIGHT")
                evidence = finding.get("evidence")
                if not isinstance(evidence, list) or not evidence:
                    errors.append(f"findings[{idx}]: evidência obrigatória")
                else:
                    for ev_idx, item in enumerate(evidence):
                        validate_evidence(
                            item,
                            index=idx,
                            root=root,
                            diff_files=diff_files,
                            errors=errors,
                        )
                path = finding.get("path")
                line = finding.get("line")
                side = finding.get("side")
                if isinstance(path, str) and isinstance(line, int) and side in SIDES:
                    if path not in diff_files:
                        errors.append(
                            f"findings[{idx}]: {path} não está no diff do PR"
                        )
                    elif line not in diff_files[path][side]:
                        errors.append(
                            f"findings[{idx}]: {path}:{line} ({side}) não está nos hunks do diff"
                        )

    tests = ledger.get("tests")
    if not isinstance(tests, list):
        errors.append("tests deve ser uma lista")
    else:
        for idx, item in enumerate(tests):
            if not isinstance(item, dict):
                errors.append(f"tests[{idx}] deve ser um objeto")
                continue
            for key in ("behavior", "success", "failure", "gap"):
                if key in item and not isinstance(item[key], str):
                    errors.append(f"tests[{idx}].{key} deve ser string")
            if not isinstance(item.get("behavior"), str) or not item["behavior"].strip():
                errors.append(f"tests[{idx}].behavior ausente")

    preview = ledger.get("preview")
    if not isinstance(preview, dict):
        errors.append("preview deve ser um objeto")
    else:
        for key in ("shown", "approved"):
            if not isinstance(preview.get(key), bool):
                errors.append(f"preview.{key} deve ser booleano")
        if not isinstance(preview.get("head_sha"), str):
            errors.append("preview.head_sha deve ser string")
        if require_approval:
            if preview.get("shown") is not True:
                errors.append("preview.shown deve ser true antes de publicar")
            if preview.get("approved") is not True:
                errors.append("preview.approved deve ser true: aguarde autorização explícita")
            if preview.get("head_sha") != head_sha:
                errors.append("preview.head_sha deve ser igual ao head_sha do ledger")
            if current_head is not None:
                if preview.get("head_sha") != current_head:
                    errors.append(
                        "o PR mudou desde a prévia: preview.head_sha difere do commit atual"
                    )
                if head_sha != current_head:
                    errors.append("head_sha do ledger difere do commit atual do PR")
    return errors


def cmd_check(args: argparse.Namespace) -> int:
    try:
        ledger = load_json(Path(args.ledger))
        diff_files = parse_diff(Path(args.diff).read_text(encoding="utf-8"))
    except (LedgerError, OSError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    errors = validate_ledger(
        ledger,
        root=Path(args.root).resolve(),
        diff_files=diff_files,
        require_approval=args.require_approval,
        current_head=args.current_head,
    )
    if errors:
        print("Ledger inválido:", file=sys.stderr)
        for item in errors:
            print(f"  erro: {item}", file=sys.stderr)
        return 1
    print("Ledger válido para prévia." if not args.require_approval else "Ledger válido para publicação.")
    return 0


def cmd_preview(args: argparse.Namespace) -> int:
    try:
        ledger = load_json(Path(args.ledger))
    except LedgerError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    findings = ledger.get("findings", [])
    card = ledger.get("card") or {}
    print(f"# Prévia da revisão — {ledger.get('repository')}#{ledger.get('pr')}")
    print()
    print(f"Commit: `{ledger.get('head_sha')}`")
    if card.get("key"):
        print(f"Card: {card.get('key')} {card.get('url') or ''}".rstrip())
    else:
        print("Card: não encontrado")
    print()
    print("## Aderência ao card")
    print()
    print("| Item | Status | Evidência |")
    print("| --- | --- | --- |")
    for item in ledger.get("scope", []):
        print(
            f"| {item.get('item', '')} | {item.get('status', '')} | "
            f"{item.get('evidence', '')} |"
        )
    print()
    print("## Comentários propostos")
    print()
    actionable = [f for f in findings if f.get("status") in ACTIONABLE]
    if not actionable:
        print("Nenhum comentário acionável.")
    for finding in actionable:
        print(
            f"### {finding.get('id')} — `{finding.get('path')}:{finding.get('line')}` "
            f"({finding.get('side')})"
        )
        print()
        print(finding.get("body", ""))
        print()
    print("## Confronto dos comentários")
    print()
    print("| ID | Status | Evidências | Ataque adversarial e resolução |")
    print("| --- | --- | --- | --- |")
    for finding in findings:
        refs = "; ".join(
            f"{ev.get('kind')}: {ev.get('locator')}"
            for ev in finding.get("evidence", [])
            if isinstance(ev, dict)
        )
        red = finding.get("red_team", {})
        attack = f"{red.get('attack', '')} → {red.get('resolution', '')}"
        print(
            f"| {finding.get('id')} | {finding.get('status')} | {refs} | {attack} |"
        )
    print()
    print("## Padrão e cobertura")
    print()
    print("| Comportamento | Sucesso | Falha | Lacuna |")
    print("| --- | --- | --- | --- |")
    for item in ledger.get("tests", []):
        print(
            f"| {item.get('behavior', '')} | {item.get('success', '')} | "
            f"{item.get('failure', '')} | {item.get('gap', '')} |"
        )
    publication = ledger.get("publication", {})
    print()
    print("## Envio proposto")
    print()
    print(f"- Ação: `{publication.get('action')}`")
    print(f"- Texto geral: `{publication.get('general_body', '')}`")
    print(f"- Comentários: {', '.join(publication.get('comment_ids', [])) or 'nenhum'}")
    print(f"- Conta revisora: `{ledger.get('reviewer_login')}`")
    return 0


def cmd_example(_: argparse.Namespace) -> int:
    example = {
        "schema_version": 1,
        "repository": "owner/repo",
        "pr": 123,
        "head_sha": "0123456789abcdef0123456789abcdef01234567",
        "base_ref": "main",
        "reviewer_login": "user",
        "self_pr": False,
        "card": {"key": "LOG-123", "url": "https://example.invalid/LOG-123"},
        "scope": [
            {"item": "critério entregue", "status": "met", "evidence": "diff: src/x.py:10"}
        ],
        "findings": [
            {
                "id": "F1",
                "status": "keep",
                "path": "src/x.py",
                "line": 10,
                "side": "RIGHT",
                "body": "Cenário concreto, mecanismo e sugestão.",
                "evidence": [
                    {"kind": "diff", "locator": "src/x.py:10", "detail": ""}
                ],
                "red_team": {
                    "attack": "O padrão já existe no repositório?",
                    "resolution": "Não existe; arquivo de referência confirma.",
                },
            }
        ],
        "tests": [
            {
                "behavior": "comportamento alterado",
                "success": "teste de sucesso",
                "failure": "teste de falha",
                "gap": "",
            }
        ],
        "preview": {"shown": False, "head_sha": "", "approved": False},
        "publication": {
            "action": "approve",
            "general_body": GENERAL_BODY,
            "comment_ids": ["F1"],
        },
    }
    print(json.dumps(example, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="valida o ledger e as linhas contra o diff")
    check.add_argument("ledger")
    check.add_argument("--diff", required=True)
    check.add_argument("--root", default=".")
    check.add_argument("--require-approval", action="store_true")
    check.add_argument("--current-head")
    check.set_defaults(func=cmd_check)

    publish = sub.add_parser("publish", help="valida a autorização antes de publicar")
    publish.add_argument("ledger")
    publish.add_argument("--diff", required=True)
    publish.add_argument("--current-head", required=True)
    publish.add_argument("--root", default=".")
    publish.set_defaults(func=cmd_check, require_approval=True)

    preview = sub.add_parser("preview", help="gera a prévia markdown a partir do ledger")
    preview.add_argument("ledger")
    preview.set_defaults(func=cmd_preview)

    example = sub.add_parser("example", help="imprime um ledger de exemplo")
    example.set_defaults(func=cmd_example)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "publish":
        args.require_approval = True
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
