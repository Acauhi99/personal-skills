#!/usr/bin/env python3
"""Validador mecânico do dossiê Decision Cortex (Python stdlib pura)."""

import json
import re
import sys
from pathlib import Path

VALID_MODES = {"architecture", "migration", "feature", "debug"}
VALID_VERIFICATION_KINDS = {"contract_property", "type_or_static", "behavior_example"}
CONTRACT_KINDS = {"contract_property", "type_or_static"}
REQUIRED_AXES = ("direct_calls", "implicit_hooks", "shared_state", "tx_and_async", "contracts")
BANNED_LAZY = {"todo", "tbd", "n/a", "none", "verificar depois", "nenhum", "-"}
EVIDENCE_RE = re.compile(r"^([^:]+):(\d+)(?:-(\d+))?$")


def fail(errors: list[str]) -> None:
    for err in errors:
        print(f"[BLOQUEADO] {err}", file=sys.stderr)
    sys.exit(1)


def is_lazy(text: str) -> bool:
    return not isinstance(text, str) or not text.strip() or text.strip().lower() in BANNED_LAZY


def check_evidence(ref: str, root: Path, scope: str, errors: list[str], label: str) -> None:
    cleaned = (ref or "").strip() if isinstance(ref, str) else ""
    if not cleaned:
        errors.append(f"{label}: referência de evidência vazia")
        return
    if scope == "greenfield" and cleaned == "USER_REQUIREMENT":
        return

    match = EVIDENCE_RE.match(cleaned)
    if not match:
        errors.append(f"{label}: formato inválido '{cleaned}' (use caminho/arquivo.ext:linha ou linha-fim)")
        return

    rel_path, start_s, end_s = match.group(1), match.group(2), match.group(3)
    fpath = root / rel_path
    if not fpath.is_file():
        errors.append(f"{label}: arquivo inexistente no disco '{rel_path}'")
        return

    total_lines = sum(1 for _ in fpath.open(encoding="utf-8", errors="ignore"))
    start = int(start_s)
    end = int(end_s or start_s)
    if start < 1 or end < start or end > total_lines:
        errors.append(
            f"{label}: intervalo {start}-{end} fora do limite real de '{rel_path}' ({total_lines} linhas)"
        )


def main() -> None:
    if len(sys.argv) < 2:
        fail(["Uso: python3 verify_dossier.py <caminho-do-json> [raiz-do-repo]"])

    dossier_path = Path(sys.argv[1])
    repo_root = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path.cwd().resolve()

    if not dossier_path.is_file():
        fail([f"Arquivo de dossiê não encontrado: {dossier_path}"])

    try:
        data = json.loads(dossier_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail([f"JSON inválido em {dossier_path}: {exc}"])

    errors: list[str] = []

    # 1. Blocos base
    for key in ("meta", "invariants", "coupling_radar", "selected_decision", "red_team_attacks", "verification_plan"):
        if not data.get(key):
            errors.append(f"Bloco obrigatório ausente ou vazio: '{key}'")

    meta = data.get("meta", {}) if isinstance(data.get("meta"), dict) else {}
    mode = meta.get("mode")
    scope = meta.get("scope", "existing_codebase")

    if mode not in VALID_MODES:
        errors.append(f"meta.mode inválido '{mode}'. Use um de: {sorted(VALID_MODES)}")

    # 2. Invariantes com evidência real
    required_cover_ids: set[str] = set()
    for idx, inv in enumerate(data.get("invariants", []), start=1):
        inv_id = inv.get("id", f"invariants[{idx}]")
        required_cover_ids.add(inv_id)
        if is_lazy(inv.get("statement", "")):
            errors.append(f"{inv_id}: statement vazio ou genérico")
        check_evidence(inv.get("evidence", ""), repo_root, scope, errors, inv_id)

    # 3. Radar de acoplamento (5 eixos obrigatórios)
    radar = data.get("coupling_radar", {}) if isinstance(data.get("coupling_radar"), dict) else {}
    for axis in REQUIRED_AXES:
        axis_data = radar.get(axis)
        if not isinstance(axis_data, dict):
            errors.append(f"coupling_radar.{axis}: eixo obrigatório ausente")
            continue
        if scope != "greenfield" and is_lazy(axis_data.get("search_cmd", "")):
            errors.append(f"coupling_radar.{axis}: falta 'search_cmd' comprovando qual busca foi executada")

    # 4. Sondas executáveis (nenhuma suposição sem prova)
    for idx, probe in enumerate(data.get("probes_executed", []), start=1):
        pid = probe.get("id", f"probes_executed[{idx}]")
        if probe.get("status") != "proven":
            errors.append(f"{pid}: sonda ainda está com status '{probe.get('status')}' (precisa ser 'proven')")
        if is_lazy(probe.get("result", "")):
            errors.append(f"{pid}: resultado da sonda vazio")

    # 5. Regras específicas por modo
    mode_requirements = {
        "architecture": ("subsystem_matrix", "options_evaluated", "selected_decision"),
        "migration": ("decision_table", "options_evaluated", "selected_decision"),
        "feature": ("state_transition_matrix", "coexistence_checks", "selected_decision"),
        "debug": ("symptom", "hypothesis_matrix", "selected_decision"),
    }
    for req_key in mode_requirements.get(mode, ()):
        if not data.get(req_key):
            errors.append(f"Modo '{mode}' exige o bloco '{req_key}'")

    if mode in {"architecture", "migration"}:
        if len(data.get("options_evaluated", [])) < 2:
            errors.append(f"Modo '{mode}' exige pelo menos 2 opções comparadas em 'options_evaluated'")

    if mode == "architecture":
        for idx, sub in enumerate(data.get("subsystem_matrix", []), start=1):
            label = f"subsystem_matrix[{idx}]({sub.get('subsystem', '?')})"
            check_evidence(sub.get("touchpoint_evidence", ""), repo_root, scope, errors, label)

    elif mode == "migration":
        for idx, rule in enumerate(data.get("decision_table", []), start=1):
            rid = rule.get("rule_id", f"decision_table[{idx}]")
            required_cover_ids.add(rid)
            check_evidence(rule.get("evidence", ""), repo_root, scope, errors, rid)

    elif mode == "feature":
        for idx, st in enumerate(data.get("state_transition_matrix", []), start=1):
            if st.get("guard_evidence"):
                check_evidence(st["guard_evidence"], repo_root, scope, errors, f"state_transition_matrix[{idx}]")
        for idx, cx in enumerate(data.get("coexistence_checks", []), start=1):
            check_evidence(cx.get("evidence", ""), repo_root, scope, errors, f"coexistence_checks[{idx}]")

    elif mode == "debug":
        hypotheses = data.get("hypothesis_matrix", [])
        if not any(h.get("status") == "confirmed" for h in hypotheses):
            errors.append("Modo 'debug' exige ao menos 1 hipótese com status 'confirmed' em 'hypothesis_matrix'")
        for idx, hyp in enumerate(hypotheses, start=1):
            hid = hyp.get("id", f"hypothesis_matrix[{idx}]")
            if hyp.get("status") == "confirmed":
                check_evidence(hyp.get("confirm_evidence", ""), repo_root, scope, errors, f"{hid}.confirm_evidence")

    # 6. Auditoria Red Team
    for idx, atk in enumerate(data.get("red_team_attacks", []), start=1):
        atk_id = atk.get("id", f"red_team_attacks[{idx}]")
        required_cover_ids.add(atk_id)
        if atk.get("counter_evidence"):
            check_evidence(atk["counter_evidence"], repo_root, scope, errors, atk_id)
        if is_lazy(atk.get("resolution", "")):
            errors.append(f"{atk_id}: ataque do Red Team sem 'resolution' concreta")

    # 7. Trava anti-afrouxamento de contratos (contract_waivers)
    waived_ids: set[str] = set()
    for idx, waiver in enumerate(data.get("contract_waivers", []), start=1):
        wid = waiver.get("target_id", f"contract_waivers[{idx}]")
        if waiver.get("approved_by_human") is not True:
            errors.append(
                f"contract_waivers[{idx}] ({wid}): proibido relaxar contrato sem 'approved_by_human': true"
            )
        if is_lazy(waiver.get("reason", "")):
            errors.append(f"contract_waivers[{idx}] ({wid}): falta 'reason' justificando a alteração do contrato")
        if waiver.get("target_id"):
            waived_ids.add(waiver["target_id"])

    # 8. Plano de verificação (contratos/propriedades + rastreabilidade)
    covered_ids: set[str] = set()
    kind_counts: dict[str, int] = {}
    for idx, test in enumerate(data.get("verification_plan", []), start=1):
        tid = test.get("id", f"verification_plan[{idx}]")
        kind = test.get("kind")
        if kind not in VALID_VERIFICATION_KINDS:
            errors.append(
                f"{tid}: campo 'kind' ausente ou inválido '{kind}'. Use um de: {sorted(VALID_VERIFICATION_KINDS)}"
            )
        else:
            kind_counts[kind] = kind_counts.get(kind, 0) + 1
            if kind in CONTRACT_KINDS and is_lazy(test.get("contract_spec", "")):
                errors.append(
                    f"{tid}: verificações do tipo '{kind}' exigem 'contract_spec' descrevendo a garantia universal (requires/ensures/totalidade)"
                )
        if is_lazy(test.get("check", "")):
            errors.append(f"{tid}: campo 'check' vazio ou genérico")
        for cid in test.get("covers_ids", []):
            covered_ids.add(cid)

    orphans = sorted(required_cover_ids - covered_ids - waived_ids)
    if orphans:
        errors.append(f"IDs órfãos sem cobertura em 'verification_plan': {orphans}")

    if errors:
        fail(errors)

    summary_kinds = ", ".join(f"{k}={v}" for k, v in sorted(kind_counts.items()))
    print(
        f"OK: Dossiê '{meta.get('slug', dossier_path.name)}' ({mode}) validado mecanicamente "
        f"— {len(covered_ids)} rastreamentos verificados ({summary_kinds})."
    )


if __name__ == "__main__":
    main()
