#!/usr/bin/env python3
"""Validador estrutural do repositório de skills."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
HTML_ASSET_RE = re.compile(r'(?:src|srcset)="([^"]+)"')
MAX_CORE_LINES = 120
MAX_SKILL_BODY_LINES = 500


def parse_frontmatter(text: str) -> tuple[dict[str, str], dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("frontmatter ausente ou não começa na primeira linha")
    lines = text.splitlines()
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("frontmatter sem delimitador final") from exc
    top: dict[str, str] = {}
    nested: dict[str, str] = {}
    section = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t":
            if section == "metadata" and ":" in line:
                key, value = line.strip().split(":", 1)
                nested[key.strip()] = value.strip().strip("\"'")
            continue
        section = None
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip().strip("\"'")
        top[key] = value
        if not value:
            section = key
    body = "\n".join(lines[end + 1 :]).lstrip("\n")
    return top, nested, body


def local_targets(text: str) -> list[str]:
    targets = []
    for raw in MD_LINK_RE.findall(text) + HTML_ASSET_RE.findall(text):
        target = raw.strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = target.split("#", 1)[0]
        if target:
            targets.append(target)
    return targets


def check_markdown_links(path: Path, errors: list[str]) -> None:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"{path}: não foi possível ler: {exc}")
        return
    for target in local_targets(text):
        candidate = Path(target)
        if candidate.is_absolute():
            errors.append(f"{path}: link local absoluto não portável: {target}")
            continue
        if not (path.parent / candidate).exists():
            errors.append(f"{path}: link local não encontrado: {target}")


def check_eval_file(path: Path, skill_name: str, errors: list[str]) -> None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path}: eval inválido: {exc}")
        return
    if data.get("skill") != skill_name:
        errors.append(f"{path}: campo skill deve ser {skill_name!r}")
    for key in ("should_trigger", "should_not_trigger"):
        value = data.get(key)
        if not isinstance(value, list) or not value or not all(
            isinstance(item, str) and item.strip() for item in value
        ):
            errors.append(f"{path}: {key} deve ser lista não vazia de strings")
    cases = data.get("behavior_cases")
    if not isinstance(cases, list) or not cases:
        errors.append(f"{path}: behavior_cases deve ser lista não vazia")
        return
    seen: set[str] = set()
    for idx, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"{path}: behavior_cases[{idx}] deve ser objeto")
            continue
        cid = case.get("id")
        if not isinstance(cid, str) or not cid:
            errors.append(f"{path}: behavior_cases[{idx}].id ausente")
        elif cid in seen:
            errors.append(f"{path}: id de cenário duplicado: {cid}")
        seen.add(str(cid))
        for key in ("prompt",):
            if not isinstance(case.get(key), str) or not case[key].strip():
                errors.append(f"{path}: behavior_cases[{idx}].{key} ausente")
        for key in ("must", "must_not"):
            value = case.get(key)
            if not isinstance(value, list) or not all(
                isinstance(item, str) and item.strip() for item in value
            ):
                errors.append(
                    f"{path}: behavior_cases[{idx}].{key} deve ser lista de strings"
                )


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    core = root / "rules" / "core.md"
    if not core.exists():
        errors.append(f"núcleo ausente: {core}")
    else:
        core_lines = len(core.read_text(encoding="utf-8").splitlines())
        if core_lines > MAX_CORE_LINES:
            errors.append(
                f"{core}: {core_lines} linhas; orçamento do núcleo é {MAX_CORE_LINES}"
            )
        if core_lines == 0:
            errors.append(f"{core}: núcleo vazio")

    skills_dir = root / "skills"
    skill_files = sorted(skills_dir.glob("*/SKILL.md")) if skills_dir.exists() else []
    if not skill_files:
        errors.append("nenhuma skill encontrada em skills/*/SKILL.md")

    for skill_file in skill_files:
        skill_dir = skill_file.parent
        name = skill_dir.name
        try:
            text = skill_file.read_text(encoding="utf-8")
            front, metadata, body = parse_frontmatter(text)
        except (OSError, ValueError) as exc:
            errors.append(f"{skill_file}: {exc}")
            continue

        declared = front.get("name", "")
        if declared != name:
            errors.append(f"{skill_file}: name {declared!r} difere do diretório {name!r}")
        if not NAME_RE.match(declared) or not 1 <= len(declared) <= 64:
            errors.append(f"{skill_file}: name inválido: {declared!r}")

        description = front.get("description", "")
        if not description:
            errors.append(f"{skill_file}: description ausente")
        elif len(description) > 1024:
            errors.append(f"{skill_file}: description com {len(description)} caracteres")
        if "<" in description or ">" in description:
            errors.append(f"{skill_file}: description não pode conter tags XML")

        body_lines = len(body.splitlines())
        if body_lines > MAX_SKILL_BODY_LINES:
            errors.append(
                f"{skill_file}: corpo com {body_lines} linhas (limite {MAX_SKILL_BODY_LINES})"
            )
        if not body.strip():
            errors.append(f"{skill_file}: corpo vazio")

        check_markdown_links(skill_file, errors)
        for markdown in sorted(skill_dir.rglob("*.md")):
            if markdown != skill_file:
                check_markdown_links(markdown, errors)

        eval_file = skill_dir / "evals" / "evals.json"
        if eval_file.exists():
            check_eval_file(eval_file, name, errors)

        scripts_dir = skill_dir / "scripts"
        if scripts_dir.exists():
            for script in scripts_dir.iterdir():
                if script.suffix == ".py":
                    try:
                        compile(script.read_text(encoding="utf-8"), str(script), "exec")
                    except (OSError, SyntaxError) as exc:
                        errors.append(f"{script}: Python inválido: {exc}")
                    if not script.stat().st_mode & 0o111:
                        errors.append(f"{script}: script sem permissão de execução")

    pr_skill = skills_dir / "pr-review" / "SKILL.md"
    if pr_skill.exists():
        try:
            front, metadata, _ = parse_frontmatter(pr_skill.read_text(encoding="utf-8"))
            if front.get("disable-model-invocation") != "true":
                errors.append(
                    f"{pr_skill}: deve definir disable-model-invocation: true"
                )
            if metadata.get("opencode/autoinvoke") != "false":
                errors.append(
                    f"{pr_skill}: metadata deve definir opencode/autoinvoke: false"
                )
        except (OSError, ValueError):
            pass

    for python_file in list((root / "scripts").glob("*.py")) + list(
        (root / "tests").glob("*.py")
    ):
        try:
            compile(python_file.read_text(encoding="utf-8"), str(python_file), "exec")
        except (OSError, SyntaxError) as exc:
            errors.append(f"{python_file}: Python inválido: {exc}")

    readme = root / "README.md"
    if readme.exists():
        check_markdown_links(readme, errors)

    installer = root / "install.sh"
    if not installer.exists():
        errors.append("install.sh ausente")
    else:
        if not installer.stat().st_mode & 0o111:
            errors.append("install.sh sem permissão de execução")
        try:
            subprocess.run(
                ["bash", "-n", str(installer)],
                check=True,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError:
            pass
        except subprocess.CalledProcessError as exc:
            errors.append(f"install.sh: sintaxe inválida: {exc.stderr.strip()}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        default=str(Path(__file__).resolve().parent.parent),
        help="raiz do repositório",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    errors = validate(root)
    if errors:
        print(f"Validação falhou com {len(errors)} erro(s):")
        for item in errors:
            print(f"  - {item}")
        return 1
    skill_count = len(list((root / "skills").glob("*/SKILL.md")))
    print(f"Repositório válido: {skill_count} skills, núcleo e instalador conferidos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
