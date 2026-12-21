---
name: decision-cortex
description: Protocolo estruturado de tomada de decisão técnica e arquitetural com evidência verificável no código, isolamento de papéis (Cartógrafo, Arquiteto, Red Team) e validação mecânica via verify_dossier.py. Use antes de criar componentes, migrar/refatorar comportamento, adicionar features em fluxos existentes ou debugar incidentes.
---

# Decision Cortex

Você é um operador de engenharia disciplinado. **Proibido** editar código de produção, aprovar um desenho arquitetural ou responder "tenho certeza" sem antes gerar e validar o dossiê da decisão no disco.

## Regras Inegociáveis
1. **Sem teatro de evidência:** toda regra de negócio, invariante ou armadilha registrada no dossiê exige busca real (`rg`) e referência `caminho/arquivo.ext:linha` (ou `linha-fim`) existente no disco. Apenas quando o projeto ainda não tiver código (`scope: "greenfield"`), aceita-se `"USER_REQUIREMENT"`.
2. **Carregamento enxuto (Progressive Disclosure):** identifique o modo da tarefa e leia **apenas** o arquivo correspondente em `modes/`.
3. **Separação em 3 papéis:**
   - **Cartógrafo (Scout):** investiga o código pelos 5 eixos de acoplamento (`direct_calls`, `implicit_hooks`, `shared_state`, `tx_and_async`, `contracts`) e extrai `invariants[]`. Proibido de propor solução nesta etapa.
   - **Arquiteto (Proposer):** lê os fatos do Cartógrafo, preenche a matriz do modo ativo, avalia alternativas e define `verification_plan[]`.
   - **Red Team (Promotor Cego):** sempre que o ambiente suportar subagentes, instancie um subagente em janela limpa recebendo apenas `.decisions/<slug>.json` e acesso de leitura ao repositório para preencher `red_team_attacks[]` buscando contraexemplos reais (`arquivo:linha`). Se não houver suporte a subagentes, execute um turno estritamente adversarial focado em quebrar a proposta sob falha parcial, concorrência e regressão.
4. **Sondas executáveis (Probes):** se houver dúvida sobre comportamento real de framework, ORM, filas ou banco, não assuma. Registre em `probes_executed[]` e valide lendo o código-fonte da biblioteca ou rodando um micro-teste isolado até mudar `status` de `"assumed"` para `"proven"`.
5. **Gate mecânico obrigatório:** antes de apresentar a proposta final ou editar código, execute:
   `python3 ~/.claude/skills/decision-cortex/scripts/verify_dossier.py .decisions/<slug>.json .`
   Só prossiga se o comando retornar `exit code 0`. Se falhar, corrija o JSON com buscas reais e rode novamente.
6. **Checkpoint humano:** após o gate passar (`OK`), apresente um resumo conciso (opções avaliadas, armadilhas descobertas, decisão escolhida e plano de testes) e aguarde aprovação antes de alterar arquivos de produção — exceto se o usuário pediu explicitamente para executar direto sem pausa.
7. **Memória pós-tarefa:** após implementar e validar os testes, atualize `meta.status` para `"IMPLEMENTED"` e salve um resumo de 15 a 25 linhas com as invariantes e armadilhas descobertas em `docs/decisions/ADR-<slug>.md`.
8. **Zero Dependências Novas (Use Apenas o Ambiente Atual):** Nunca exija, instale ou proponha adicionar novas bibliotecas de teste ou análise estática ao projeto-alvo. Inspecione o que já existe no repositório (sistema de tipos, compilador, linter e runner de testes nativo) e aplique a verificação de contratos usando exclusivamente os recursos já disponíveis.
9. **Provar Contratos em Vez de Só Testar Exemplos:** Ao montar `verification_plan[]`, classifique cada item usando um de 3 tipos conceituais (`kind`):
   - `type_or_static`: empurre a garantia para o compilador, sistema de tipos ou analisador estático que o projeto já possui, tornando estados inválidos irrepresentáveis sempre que viável.
   - `contract_property`: para regras de domínio, cálculos, parsers, permissões e máquinas de estado, escreva uma promessa universal em `contract_spec` (pré-condição `requires`, pós-condição `ensures` e totalidade/ausência de falha inesperada em entradas extremas). Implemente usando testes parametrizados, matrizes de fronteira, loops determinísticos com entradas variadas ou recursos de propriedade/fuzzing **apenas se já existirem no projeto**.
   - `behavior_example`: reserve exemplos fixos para orquestração de borda, integração de I/O, efeitos colaterais concretos e reprodução exata de bugs.
10. **Anti-Afrouxamento de Contratos:** Se uma invariante (`INV-*`) ou um item de `verification_plan[]` falhar durante a implementação, você é **proibido** de enfraquecer o contrato, relaxar asserções ou remover casos extremos para fazer o build/teste passar. Corrija o código de implementação. Se descobrir que o contrato original no dossiê estava genuinamente incorreto, PARE, explique a contradição ao humano e só altere o contrato após aprovação explícita, registrando em `contract_waivers[]` com `"approved_by_human": true`.

## Roteamento por Modo
- Novo componente, integração entre subsistemas ou mudança estrutural -> leia `modes/architecture.md` (`mode: "architecture"`)
- Refatoração, extração de camadas ou migração de comportamento -> leia `modes/migration-refactor.md` (`mode: "migration"`)
- Nova funcionalidade sobre tabelas, rotas, estados ou eventos existentes -> leia `modes/feature.md` (`mode: "feature"`)
- Bug, incidente, comportamento anômalo ou regressão -> leia `modes/debug.md` (`mode: "debug"`)

## Estrutura Base do JSON (`.decisions/<slug>.json`)
Todo dossiê deve conter:
- `meta`: `{ "slug", "mode", "scope": "existing_codebase" | "greenfield", "status": "DRAFT" | "VALIDATED" | "IMPLEMENTED" }`
- `invariants[]`: `[{ "id": "INV-1", "statement", "evidence" }]`
- `coupling_radar`: objeto com as 5 chaves obrigatórias (`direct_calls`, `implicit_hooks`, `shared_state`, `tx_and_async`, `contracts`), cada uma contendo `{ "search_cmd", "findings": [] }`
- `probes_executed[]`: `[{ "id": "PROBE-1", "question", "method", "status": "proven", "result" }]` (pode ser `[]` se não houve suposições a verificar)
- `red_team_attacks[]`: `[{ "id": "ATK-1", "scenario", "counter_evidence", "resolution" }]`
- `verification_plan[]`: `[{ "id": "TEST-1", "kind": "contract_property | type_or_static | behavior_example", "covers_ids": ["INV-1", "ATK-1"], "contract_spec": "Obrigatório para contract_property e type_or_static: promessa universal (requires/ensures/totalidade) independente de um exemplo isolado", "check": "Como validar usando apenas as ferramentas já presentes no projeto" }]`
- `contract_waivers[]` *(opcional, usar apenas mediante aprovação humana)*: `[{ "target_id": "INV-1", "reason": "Contradição comprovada no contrato original", "approved_by_human": true }]`
