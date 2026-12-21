# Modo: Feature (`mode: "feature"`)

Use ao adicionar um novo comportamento em um sistema existente que compartilha tabelas, filas, eventos ou telas com fluxos antigos.

## Fluxo
1. **Cartógrafo:** levante todos os fluxos vizinhos que leem ou gravam nas mesmas entidades, caches ou eventos usando `coupling_radar`.
2. **Sondas:** verifique retrocompatibilidade de payloads, colunas novas nulas/default e consumidores antigos.
3. **Arquiteto:** preencha `state_transition_matrix[]` para o comportamento novo e `coexistence_checks[]` para os fluxos legados adjacentes.
4. **Red Team:** ataque com cenários de rollout parcial, feature flag alternando estado, payloads antigos e retentativas duplicadas.
5. **Gate:** rode `verify_dossier.py` antes de codar.

## Diretriz de Verificação por Contratos
Sempre que a feature introduzir ou alterar estados (`state_transition_matrix[]`), inclua itens `contract_property` em `verification_plan[]` validando tanto transições permitidas quanto rejeição segura de transições inválidas e entradas extremas. Use apenas os recursos já presentes no projeto, sem adicionar dependências.

## Blocos Obrigatórios no JSON
```json
{
  "state_transition_matrix": [
    {
      "from_state": "Estado atual",
      "event_or_input": "Ação ou entrada recebida",
      "to_state": "Novo estado esperado",
      "side_effects": ["Efeitos colaterais esperados"],
      "guard_evidence": "caminho/arquivo.ext:50-72"
    }
  ],
  "coexistence_checks": [
    {
      "adjacent_flow": "Nome do fluxo existente que toca os mesmos dados",
      "evidence": "caminho/outro_arquivo.ext:88-105",
      "regression_risk": "O que poderia quebrar neste fluxo vizinho",
      "mitigation": "Como a implementação evita a quebra"
    }
  ],
  "selected_decision": {
    "chosen_option": "Abordagem escolhida (incluindo estratégia de flag/rollback se aplicável)",
    "rationale": "Justificativa técnica",
    "protects_invariants": ["INV-1"]
  }
}
```
