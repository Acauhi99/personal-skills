#!/usr/bin/env python3
"""Gate local para revisão de documentação.

Subcomandos:
  preserve ORIGINAL REVISED   compara invariantes técnicos entre dois textos
  refs FILE [FILE ...]        confere links locais e referências caminho:linha
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

URL_RE = re.compile(r"https?://[^\s<>)\]]+")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
NORMATIVE_RE = re.compile(
    r"(?<![A-Za-z])(?:MUST NOT|MUST|SHOULD NOT|SHOULD|MAY|REQUIRED)(?![A-Za-z])"
    r"|(?<![A-Za-zÀ-ÿ])(?:não deve|deve|obrigatório|proibido)(?![A-Za-zÀ-ÿ])",
    re.IGNORECASE,
)
# Qualquer número conta, com sufixo colado (512MB, 10x, 1h30) ou unidade separada (30 s).
# A pontuação da frase não faz parte do número: "500." é a quantidade 500.
QUANTITY_RE = re.compile(
    r"(?<![\w.,])"
    r"(?:\d{4}-\d{2}-\d{2}"
    r"|[vV]?\d+(?:[.,]\d+)*"
    r"(?:\s?(?:%|(?i:ms|s|min|h|d|w|kb|mb|gb|tb|rps|req/s)(?!\w))|\w*))"
    r"(?!\w|[.,]\d)"
)
# Numeração de lista ordenada e de título é estrutura, não quantidade.
NUMBERING_RE = re.compile(
    r"^([ \t]*(?:>[ \t]*)*(?:#{1,6}[ \t]+)?)\d{1,2}[.)](?=[ \t])", re.MULTILINE
)
PATH_REF_RE = re.compile(
    r"(?<![\w/])((?:~|\.{0,2}/)?(?:[\w.-]+/)*[\w.-]+\.[A-Za-z0-9]+):(\d+)(?:-(\d+))?"
)


def _quantities(text: str) -> set[str]:
    # URLs já são uma categoria própria; seus números não contam de novo.
    prose = NUMBERING_RE.sub(r"\1", URL_RE.sub(" ", text))
    return {match.group(0) for match in QUANTITY_RE.finditer(prose)}


def extract_invariants(text: str) -> dict[str, set[str]]:
    urls = {u.rstrip(".,;:!?") for u in URL_RE.findall(text)}
    md_targets = set()
    for target in MD_LINK_RE.findall(text):
        if target.startswith(("http://", "https://")):
            md_targets.add(target.rstrip(".,;:!?"))
    code = {c.strip() for c in INLINE_CODE_RE.findall(text) if c.strip()}
    return {
        "quantities": _quantities(text),
        "normative": {m.group(0).casefold() for m in NORMATIVE_RE.finditer(text)},
        "urls": urls | md_targets,
        "code": code,
    }


def _allow_matches(token: str, allowed: set[str]) -> bool:
    return token in allowed or token.casefold() in allowed


def cmd_preserve(args: argparse.Namespace) -> int:
    original_path = Path(args.original)
    revised_path = Path(args.revised)
    try:
        original = original_path.read_text(encoding="utf-8")
        revised = revised_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2

    before = extract_invariants(original)
    after = extract_invariants(revised)
    allowed = set(args.allow_dropped or [])
    report: dict[str, dict[str, list[str]]] = {
        "quantities": {"missing": [], "allowed": []},
        "normative": {"missing": [], "allowed": []},
        "urls": {"missing": [], "allowed": []},
        "code": {"missing": [], "allowed": []},
    }
    errors: list[str] = []
    warnings: list[str] = []

    for category in ("quantities", "normative", "urls", "code"):
        for token in sorted(before[category] - after[category]):
            if _allow_matches(token, allowed):
                report[category]["allowed"].append(token)
                continue
            report[category]["missing"].append(token)
            message = f"{category}: {token}"
            if category == "code" and not args.strict_code:
                warnings.append(message)
            else:
                errors.append(message)

    result = {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "report": report,
        "strict_code": bool(args.strict_code),
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            "Invariantes preservados." if not errors else "Invariantes ausentes na revisão:"
        )
        for item in errors:
            print(f"  erro: {item}")
        for item in warnings:
            print(f"  aviso: {item}")
        allowed_all = [
            token
            for category in report.values()
            for token in category["allowed"]
        ]
        if allowed_all:
            print("  permitidos explicitamente: " + ", ".join(sorted(allowed_all)))
        if errors:
            print(
                "Revise o texto. Se a remoção for intencional, registre o motivo e "
                "repita com --allow-dropped TOKEN."
            )
    return 0 if not errors else 1


def _normalize_link_target(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    return target.split("#", 1)[0]


def _line_count(path: Path) -> int:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            return sum(1 for _ in handle)
    except OSError:
        return 0


def check_file(file_path: Path, root: Path, check_path_refs: bool) -> list[str]:
    errors: list[str] = []
    try:
        text = file_path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"{file_path}: não foi possível ler ({exc})"]

    for lineno, line in enumerate(text.splitlines(), start=1):
        for raw_target in MD_LINK_RE.findall(line):
            target = raw_target.strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            local = _normalize_link_target(target)
            if not local:
                continue
            candidate = Path(local)
            if not candidate.is_absolute():
                candidate = file_path.parent / candidate
            if not candidate.exists():
                errors.append(f"{file_path}:{lineno}: link local não encontrado: {target}")

        if not check_path_refs:
            continue
        for code_span in INLINE_CODE_RE.findall(line):
            for match in PATH_REF_RE.finditer(code_span):
                raw_path, start, end = match.groups()
                candidate = Path(raw_path).expanduser()
                if not candidate.is_absolute():
                    candidate = root / candidate
                if not candidate.exists():
                    errors.append(
                        f"{file_path}:{lineno}: referência local não encontrada: {match.group(0)}"
                    )
                    continue
                last = int(end or start)
                if last < 1 or last > _line_count(candidate):
                    errors.append(
                        f"{file_path}:{lineno}: linha fora do arquivo: {match.group(0)}"
                    )
    return errors


def cmd_refs(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    all_errors: list[str] = []
    for raw_file in args.files:
        file_path = Path(raw_file)
        all_errors.extend(check_file(file_path, root, args.path_refs))
    result = {"ok": not all_errors, "errors": all_errors}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif all_errors:
        print("Referências locais com problema:")
        for item in all_errors:
            print(f"  erro: {item}")
    else:
        print("Referências locais resolvem.")
    return 0 if not all_errors else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    preserve = sub.add_parser("preserve", help="compara invariantes entre original e revisão")
    preserve.add_argument("original")
    preserve.add_argument("revised")
    preserve.add_argument(
        "--allow-dropped",
        action="append",
        metavar="TOKEN",
        help="permite remover um token específico; repetível",
    )
    preserve.add_argument(
        "--strict-code",
        action="store_true",
        help="trata remoção de trecho em código inline como erro",
    )
    preserve.add_argument("--json", action="store_true")
    preserve.set_defaults(func=cmd_preserve)

    refs = sub.add_parser("refs", help="valida links locais em arquivos Markdown")
    refs.add_argument("files", nargs="+")
    refs.add_argument("--root", default=".", help="raiz para resolver referências caminho:linha")
    refs.add_argument(
        "--path-refs",
        action="store_true",
        help="também confere caminho:linha em código inline",
    )
    refs.add_argument("--json", action="store_true")
    refs.set_defaults(func=cmd_refs)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
