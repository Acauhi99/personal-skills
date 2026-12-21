# Modo: Debug (`mode: "debug"`)

Use para investigar bugs, incidentes, condições de corrida, divergência de dados ou regressões.

## Fluxo
1. **Cartógrafo:** rastreie o caminho completo do sintoma pelos 5 eixos de acoplamento com `arquivo:linha` (controllers, queries, observers, jobs, caches).
2. **Sondas:** rode reprodução mínima, leitura de logs ou teste isolado em `probes_executed[]` para eliminar achismos.
3. **Arquiteto:** formule hipóteses concorrentes (`H1..Hn`) em `hypothesis_matrix[]`, registrando explicitamente o que **confirma** e o que **refuta** cada hipótese. Pelo menos uma hipótese deve terminar com `status: "confirmed"` antes de codar o fix.
4. **Red Team:** questione se a hipótese confirmada explica 100% do sintoma ou se há uma causa raiz composta/efeito colateral secundário.
5. **Gate:** rode `verify_dossier.py`. O `verification_plan[]` deve incluir um teste automatizado que reproduza o bug antes do fix.

## Diretriz de Verificação por Contratos
Exija um teste `behavior_example` que reproduza o contraexemplo exato do incidente antes do fix. Quando a causa raiz envolver fronteira de domínio, cálculo ou estado, exija também um `contract_property` cobrindo a família inteira de entradas equivalentes. Use apenas os recursos já presentes no projeto, sem adicionar dependências.

## Blocos Obrigatórios no JSON
```json
{
  "symptom": "Descrição objetiva do erro, frequência e contexto exato",
  "hypothesis_matrix": [
    {
      "id": "H1",
      "hypothesis": "Descrição da possível causa raiz",
      "confirm_evidence": "caminho/arquivo.ext:90-112",
      "refute_evidence": "O que invalidaria esta hipótese ou por que foi descartada",
      "status": "confirmed"
    }
  ],
  "selected_decision": {
    "root_cause_id": "H1",
    "fix_rationale": "Por que a correção elimina a causa raiz sem mascarar o sintoma",
    "protects_invariants": ["INV-1"],
    "prevention_guard": "Validação, lock, constraint ou teste para evitar recorrência"
  }
}
```
