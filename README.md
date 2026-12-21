# Personal Skills

**Regras que não podem depender de memória. Procedimentos que não precisam ocupar contexto.**

[![Agent Skills](https://img.shields.io/badge/formato-Agent%20Skills-0ea5e9?style=flat-square)](https://agentskills.io/specification)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skills-d97757?style=flat-square)](https://code.claude.com/docs/en/skills)
[![OpenCode](https://img.shields.io/badge/OpenCode-skills-111827?style=flat-square)](https://opencode.ai/docs/skills/)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-22c55e?style=flat-square)](LICENSE)

Coleção pessoal de skills para Claude Code e OpenCode. Um núcleo pequeno fica sempre ativo para garantir evidência, citação e verificação; procedimentos maiores carregam sob demanda, com referências condicionais e gates executáveis.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/architecture-light.svg">
  <img alt="Diagrama da arquitetura: núcleo sempre ativo à esquerda; skills, referências condicionais e gates sob demanda à direita" src="assets/architecture-light.svg" width="100%">
</picture>

## Em 30 segundos

- **Sempre ativo:** `rules/core.md` entra em toda sessão, com ou sem skill carregada.
- **Sob demanda:** cada skill carrega só quando a tarefa combina com a descrição; o restante fica em `references/` e `scripts/`.
- **Verificação antes de concluir:** afirmação factual recebe origem; resultado só é declarado depois de observado; limitação é admitida.
- **Ação externa com controle:** `pr-review` nunca ativa sozinha e nenhuma publicação acontece sem prévia e autorização vinculada ao commit atual.

```sh
git clone https://github.com/Acauhi99/personal-skills.git "$HOME/dev/personal/personal-skills"
cd "$HOME/dev/personal/personal-skills"
./install.sh
```

## Duas camadas, um contrato

| Camada | Arquivo | Quando entra no contexto | Responsabilidade |
| --- | --- | --- | --- |
| Núcleo | [`rules/core.md`](rules/core.md) | Toda sessão | Evidência, referências, verificação antes de concluir, limites de ação |
| Skill | `skills/<nome>/SKILL.md` | Quando a descrição combina ou o usuário invoca | Procedimento específico, com contrato próprio de qualidade |
| Referência | `references/` da skill | Só quando a skill manda ler | Catálogo, playbook ou formato detalhado |
| Gate | `scripts/` da skill | Antes de concluir ou publicar | Checagem mecânica de evidência, preservação ou autorização |

```mermaid
flowchart LR
  P[Pedido] --> N[Núcleo sempre ativo]
  N --> S{Skill aplicável?}
  S -- não --> V[Executar e verificar]
  S -- sim --> K[Carregar uma skill]
  K --> R[Referências condicionais]
  R --> G[Gate, se existir]
  G --> V
  V --> O[Resposta com evidência]
```

O núcleo não substitui regras do projeto ou instruções mais específicas do usuário: ele estabelece o mínimo que continua valendo quando nenhuma skill carrega.

### Sempre ativo

[`rules/core.md`](rules/core.md) tem menos de 40 linhas e cobre três decisões que não podem depender de ativação:

1. **Evidência:** toda afirmação factual relevante aponta para artefato local, fonte consultada, dado observado ou registro; fato, inferência e limitação ficam separados.
2. **Verificação:** antes de dizer que algo funciona, define o resultado esperado e observa o resultado real pelo caminho que o usuário percorre.
3. **Limites:** ação externa ou difícil de reverter exige prévia e autorização; `pr-review` só carrega por invocação explícita.

O instalador coloca o núcleo em duas superfícies persistentes:

| Ambiente | Destino | Mecanismo |
| --- | --- | --- |
| Claude Code | `~/.claude/rules/personal-skills-core.md` | Link simbólico para `rules/core.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` | Bloco gerenciado entre marcadores `personal-skills:core` |

O instalador não cria `AGENTS.md` por cima de um fallback existente para `~/.claude/CLAUDE.md`, porque isso faria o OpenCode parar de ler as instruções antigas. Nesse caso ele informa o conflito; a criação explícita exige `--create-opencode-agents` depois de migrar as regras.

## Skills sob demanda

| Skill | Carrega quando | O que garante |
| --- | --- | --- |
| [`decision-cortex`](skills/decision-cortex/SKILL.md) | Arquitetura, migração, feature em fluxo existente ou debug | Dossiê com evidência local, separação entre investigação, proposta e Red Team, validação mecânica antes de alterar produção |
| [`documentation-de-slop`](skills/documentation-de-slop/SKILL.md) | Revisar, auditar ou reescrever documentação técnica | Inventário de fatos e invariantes, edição no limiar do problema, leitura adversarial e `verify_doc.py` |
| [`pr-review`](skills/pr-review/SKILL.md) | **Somente invocação explícita** | Aderência ao card, padrões, simplicidade, testes, Red Team, prévia e autorização vinculada ao commit |
| [`referencias`](skills/referencias/SKILL.md) | Múltiplas fontes, versão/data, conflito ou auditoria de citações | Protocolo de evidência agnóstico de ferramenta: tipos de evidência, hierarquia de fontes, conflitos e padrões de citação |
| [`revisao-de-qualidade`](skills/revisao-de-qualidade/SKILL.md) | Verificação de código, documentação, dados ou artefatos de agente | Oráculo antes da observação, sonda mínima, caso de falha, ataque a falsos positivos e checagem integrada |

### Contratos que não mudam

- **`documentation-de-slop`:** quando edita arquivo, compara original e revisão com `verify_doc.py preserve` e confere links e referências locais com `verify_doc.py refs`. Remoção intencional de quantidade, norma ou URL exige justificativa e `--allow-dropped`.
- **`pr-review`:** frontmatter desliga invocação automática nas duas plataformas (`disable-model-invocation` e `metadata.opencode/autoinvoke`). O ledger temporário guarda escopo, achados, evidências, ataque adversarial, cobertura e prévia. `verify_review.py check` valida antes de mostrar; `verify_review.py publish` recusa prévia sem autorização ou de commit diferente do atual.
- **`referencias`:** não depende de produto nem de tecnologia. Classifica a evidência pelo que ela prova; formatos específicos de uma ferramenta ficam na skill que opera essa ferramenta.
- **`revisao-de-qualidade`:** cada artefato tem seu playbook; a skill não substitui o gate do domínio nem declara verificado o que não foi executado.

## Instalação

Requisitos: Git, Bash e Python 3.9+ para os gates e o validador. O validador e os gates usam apenas a biblioteca padrão.

```sh
git clone https://github.com/Acauhi99/personal-skills.git "$HOME/dev/personal/personal-skills"
cd "$HOME/dev/personal/personal-skills"
./install.sh --dry-run   # mostra o que será criado
./install.sh             # instala skills e núcleo
```

O comando padrão cria os links das skills em `~/.claude/skills`, a regra pessoal do núcleo em `~/.claude/rules` e o bloco do núcleo em `~/.config/opencode/AGENTS.md`. É possível instalar ou remover partes:

```sh
./install.sh referencias --no-core    # apenas uma skill, sem núcleo
./install.sh --core-only              # apenas o núcleo persistente
./install.sh --no-opencode            # não mexe no AGENTS.md do OpenCode
./install.sh --uninstall              # remove apenas links e blocos deste repositório
```

O instalador nunca substitui diretório ou arquivo real. Um link que aponta para outro local só é trocado com `--force`. A remoção preserva todo o conteúdo que não foi criado por este repositório.

Destinos configuráveis:

| Variável | Padrão |
| --- | --- |
| `SKILLS_DIR` | `~/.claude/skills` |
| `CLAUDE_RULES_DIR` | `~/.claude/rules` |
| `OPENCODE_AGENTS` | `${XDG_CONFIG_HOME:-~/.config}/opencode/AGENTS.md` |

Atualizar o clone atualiza as skills e a regra do Claude automaticamente, porque são links simbólicos. O bloco do OpenCode é conteúdo copiado; depois de puxar mudança em `rules/core.md`, rode `./install.sh --core-only` para sincronizar.

## Uso no dia a dia

| Situação | Claude Code | OpenCode |
| --- | --- | --- |
| Aplicar o núcleo | Automático em toda sessão | Automático em toda sessão |
| Invocar uma skill pelo nome | `/documentation-de-slop` | `@documentation-de-slop` ou pedido que descreva a tarefa |
| Revisar PR | `/pr-review` com o número ou link | `@pr-review` ou pedido explícito de uso da skill |
| Deixar o modelo escolher skill por descrição | Válido para skills que não são explícitas | Válido para skills que não são explícitas |

`pr-review` é a única skill com invocação automática bloqueada. Nas plataformas que respeitam o bloqueio, ela não aparece na lista de skills oferecidas ao modelo; o usuário ainda a invoca explicitamente pelo nome. As outras podem ser carregadas pela descrição quando o pedido combina, sem prejuízo de o usuário invocá-las diretamente.

## Qualidade e avaliação

```sh
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -v
```

O validador confere frontmatter, nomes, descrições, orçamento de linhas, links locais, sintaxe dos scripts e a configuração explícita da `pr-review`. Os testes cobrem instalação em diretório temporário, conflitos, fallback do OpenCode, atualização idempotente, remoção, preservação de invariantes, referências locais e os gates de prévia/publicação.

Cada skill tem cenários em `skills/<nome>/evals/evals.json`: pedidos que devem ativar, pedidos que não devem ativar e casos de comportamento. Eles servem de roteiro para avaliação no agente e não são executados automaticamente pelo `unittest`.

## Estrutura

```text
.
├── rules/
│   └── core.md                  # núcleo sempre ativo
├── skills/
│   ├── decision-cortex/
│   ├── documentation-de-slop/
│   │   ├── references/
│   │   ├── scripts/verify_doc.py
│   │   └── evals/
│   ├── pr-review/
│   │   ├── references/
│   │   ├── scripts/verify_review.py
│   │   └── evals/
│   ├── referencias/
│   └── revisao-de-qualidade/
├── scripts/validate_repo.py
├── tests/
├── assets/
├── install.sh
└── README.md
```

Cada skill segue o formato Agent Skills: `SKILL.md` com `name` e `description`, arquivos de apoio relativos ao diretório da skill e scripts executáveis.

## Base nas fontes oficiais

- [Agent Skills: como funciona e boas práticas](https://agentskills.io/skill-creation/best-practices) — progressive disclosure, descrição como gatilho e limite recomendado do corpo da skill.
- [Claude Code: skills](https://code.claude.com/docs/en/skills) — frontmatter, invocação explícita e carregamento sob demanda.
- [Claude Code: memória e regras](https://code.claude.com/docs/en/memory) — camada persistente em `CLAUDE.md` e `~/.claude/rules/`.
- [OpenCode: skills](https://opencode.ai/docs/skills/) — descoberta, descrição, permissões e controle de invocação.
- [OpenCode: regras](https://opencode.ai/docs/rules/) — `AGENTS.md` global e por projeto, incluindo o fallback para o Claude Code.

## Licença

Distribuído sob a [licença MIT](LICENSE).
