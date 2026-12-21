# Modo: Migration & Refactor (`mode: "migration"`)

Use para quebrar Controllers/Services inchados, extrair camadas ou migrar comportamento preservando paridade funcional.

## Fluxo
1. **Cartógrafo:** mapeie todas as entradas, ramificações de negócio, códigos de erro/exceções e efeitos colaterais do código atual nos 5 eixos com `arquivo:linha`.
2. **Sondas:** valide se o novo formato altera disparos implícitos do framework/ORM (ex.: `update` em lote pulando hooks).
3. **Arquiteto:** monte `decision_table[]` (regras `R1..Rn` cobrindo combinações reais de entrada, estado, saída e efeitos colaterais) e compare **pelo menos 2 opções** em `options_evaluated[]` (ex.: migração em fatias / *Strangler* vs. reescrita direta).
4. **Red Team:** procure ramos condicionais esquecidos, inversão na ordem de efeitos colaterais e quebra de contratos públicos.
5. **Gate:** rode `verify_dossier.py`. Cada `rule_id` (`R1..Rn`), `INV-*` e `ATK-*` deve estar coberto em `verification_plan[]`.
6. **Execução segura:** garanta testes de caracterização verdes contra o código atual antes de refatorar, e rode os mesmos testes após a refatoração.

## Diretriz de Verificação por Contratos
Combine `behavior_example` para comprovar paridade dos caminhos concretos do legado na borda com `contract_property` para garantias universais e casos extremos da lógica extraída, garantindo que nenhuma simplificação afrouxe o contrato original. Use apenas os recursos já presentes no projeto, sem adicionar dependências.

## Blocos Obrigatórios no JSON
```json
{
  "decision_table": [
    {
      "rule_id": "R1",
      "conditions": "Condições de entrada e estado inicial",
      "expected_outcome": "Retorno, status HTTP ou exceção esperada",
      "expected_side_effects": ["Efeitos em banco, filas, e-mails ou HTTP"],
      "evidence": "caminho/arquivo.ext:120-145"
    }
  ],
  "options_evaluated": [
    {
      "id": "OPT-A",
      "name": "Extração incremental",
      "blast_radius": "baixo",
      "rollback_cost": "baixo",
      "tradeoff": "Prós e contras"
    },
    {
      "id": "OPT-B",
      "name": "Reestruturação completa",
      "blast_radius": "médio",
      "rollback_cost": "médio",
      "tradeoff": "Prós e contras"
    }
  ],
  "selected_decision": {
    "chosen_option": "OPT-A",
    "rationale": "Por que esta estratégia reduz risco de regressão",
    "protects_invariants": ["INV-1"],
    "parity_strategy": "Como a equivalência antes/depois será comprovada"
  }
}
```
