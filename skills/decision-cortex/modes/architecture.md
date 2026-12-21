# Modo: Architecture (`mode: "architecture"`)

Use para criar novos componentes, integrar múltiplos subsistemas ou mudar fronteiras arquiteturais.

## Fluxo
1. **Cartógrafo:** rode `rg` nos 5 eixos de `coupling_radar` e liste `invariants[]` com `arquivo:linha`.
2. **Sondas:** confirme comportamentos implícitos (observers, transações, idempotência, retries) em `probes_executed[]`.
3. **Arquiteto:** mapeie cada subsistema tocado em `subsystem_matrix[]` e compare **pelo menos 2 opções** em `options_evaluated[]` (sendo obrigatoriamente uma delas uma alternativa incremental / *minimal seam* com `blast_radius` e `rollback_cost`).
4. **Red Team:** ataque o desenho procurando falhas parciais (ex.: HTTP bem-sucedido + rollback de banco), duplicação de efeitos colaterais e concorrência.
5. **Gate:** rode `verify_dossier.py` até retornar `exit code 0`.

## Diretriz de Verificação por Contratos
Priorize itens `type_or_static` para contratos entre fronteiras/módulos sempre que o sistema de tipos do projeto permitir, tornando estados inválidos irrepresentáveis. Use `contract_property` para invariantes de domínio e falhas parciais, com `contract_spec` explícito (requires/ensures/totalidade). Aplique tudo com os recursos já presentes no projeto, sem adicionar dependências.

## Blocos Obrigatórios no JSON
```json
{
  "subsystem_matrix": [
    {
      "subsystem": "Nome do Subsistema",
      "touchpoint_evidence": "caminho/arquivo.ext:10-40",
      "interaction_type": "HTTP síncrono | Evento | Observer | SQL direto",
      "hidden_quirk_found": "Comportamento oculto ou acoplamento descoberto",
      "failure_handling": "Como o novo componente reage se este subsistema falhar"
    }
  ],
  "options_evaluated": [
    {
      "id": "OPT-A",
      "name": "Opção Incremental (Minimal Seam)",
      "blast_radius": "baixo",
      "rollback_cost": "trivial",
      "tradeoff": "Prós e contras objetivos"
    },
    {
      "id": "OPT-B",
      "name": "Opção Estrutural Completa",
      "blast_radius": "alto",
      "rollback_cost": "médio-alto",
      "tradeoff": "Prós e contras objetivos"
    }
  ],
  "selected_decision": {
    "chosen_option": "OPT-A",
    "rationale": "Justificativa baseada nos fatos e trade-offs",
    "protects_invariants": ["INV-1"],
    "addresses_quirks": ["Resumo das armadilhas tratadas"]
  }
}
```
