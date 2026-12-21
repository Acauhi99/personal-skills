# Skills pessoais

Coleção de skills pessoais para agentes de código, versionadas neste repositório e instaladas por links simbólicos em `~/.claude/skills`. O Claude Code lê esse diretório como skills pessoais, e o OpenCode também o descobre automaticamente. Uma instalação atende os dois.

Cada skill é um diretório com um `SKILL.md` (instruções e metadados) e, quando necessário, scripts ou referências de apoio.

## Skills disponíveis

| Skill | Para que serve |
| --- | --- |
| [`decision-cortex`](skills/decision-cortex/SKILL.md) | Protocolo de decisão técnica e arquitetural: investiga o código, compara alternativas, audita a proposta com Red Team e valida o dossiê mecanicamente antes de alterar produção. |
| [`documentation-de-slop`](skills/documentation-de-slop/SKILL.md) | Revisa documentação técnica para remover escrita genérica ou artificial, reduzir ambiguidade e excesso de explicação sem perder precisão. |
| [`pr-review`](skills/pr-review/SKILL.md) | Prepara revisões de PR com checagem contra o Jira, padrões do repositório, testes e referências verificáveis; mostra os comentários antes de publicar. |
| [`referencias`](skills/referencias/SKILL.md) | Orienta a citar a origem de cada afirmação nas respostas, com links e evidências locais. |
| [`revisao-de-qualidade`](skills/revisao-de-qualidade/SKILL.md) | Define como verificar código, documentação e dados durante a execução e ao concluir uma entrega. |

## Estrutura do repositório

```text
.
├── install.sh
├── skills/
│   ├── decision-cortex/
│   │   ├── SKILL.md
│   │   ├── modes/
│   │   │   ├── architecture.md
│   │   │   ├── migration-refactor.md
│   │   │   ├── feature.md
│   │   │   └── debug.md
│   │   └── scripts/
│   │       └── verify_dossier.py
│   ├── documentation-de-slop/SKILL.md
│   ├── pr-review/SKILL.md
│   ├── referencias/SKILL.md
│   └── revisao-de-qualidade/SKILL.md
├── README.md
└── LICENSE
```

O `install.sh` apenas cria links simbólicos de `skills/<nome>` em `~/.claude/skills/<nome>`; os arquivos continuam neste clone.

## Requisitos

- Git e Bash para clonar e instalar.
- Python 3.9 ou mais recente apenas para usar o `decision-cortex`; o validador `scripts/verify_dossier.py` usa somente a biblioteca padrão.
- Claude Code e/ou OpenCode V2.

## Instalação

Clone o repositório em um diretório estável e execute o instalador:

```sh
mkdir -p "$HOME/dev/personal"
git clone https://github.com/Acauhi99/personal-skills.git "$HOME/dev/personal/personal-skills"
cd "$HOME/dev/personal/personal-skills"
./install.sh
```

O comando cria um link simbólico para cada skill em `~/.claude/skills`, criando o diretório se necessário. É possível instalar apenas algumas skills informando os nomes:

```sh
./install.sh decision-cortex
```

Outras opções:

```sh
./install.sh --dry-run   # mostra o que seria feito, sem alterar nada
./install.sh --force     # troca links simbólicos que apontam para outro local
./install.sh --help
```

O instalador nunca substitui diretórios ou arquivos reais. Se `~/.claude/skills/<nome>` já existir sem ser um link para este repositório, ele informa o conflito, não altera o destino e termina com código diferente de zero. Nesse caso, mova ou remova o item existente antes de rodar o instalador de novo.

O destino padrão é `~/.claude/skills`. Para instalar em outro diretório, defina `SKILLS_DIR`:

```sh
SKILLS_DIR="$HOME/outro/diretorio" ./install.sh
```

O `decision-cortex` chama o próprio validador por `~/.claude/skills/decision-cortex/scripts/verify_dossier.py`; se mudar o destino dele, ajuste esse comando no `SKILL.md`.

### Claude Code e OpenCode

O Claude Code carrega skills pessoais de `~/.claude/skills`. O OpenCode V2 procura skills globais em `~/.config/opencode/skills` e, por compatibilidade, também em `~/.claude/skills`. Por isso o destino padrão funciona nos dois sem configuração extra.

Depois de instalar:

- No Claude Code, invoque uma skill pelo nome, como `/decision-cortex`, ou deixe o agente carregá-la pela descrição.
- No OpenCode, mencione `@decision-cortex` ou deixe o agente carregá-la pela descrição.

## Atualização

Como as skills são links simbólicos para este clone, basta atualizar o repositório:

```sh
git -C "$HOME/dev/personal/personal-skills" pull --ff-only
```

Quando uma skill nova for adicionada ao repositório, rode `./install.sh` de novo para criar o link dela. Skills removidas do repositório deixam o link antigo apontando para um caminho inexistente; apague o link manualmente:

```sh
rm ~/.claude/skills/nome-da-skill
```

## Desinstalação

Remova os links simbólicos das skills que não quiser mais usar:

```sh
rm ~/.claude/skills/decision-cortex
```

Remover o link não apaga o conteúdo no clone. Para desinstalar tudo, apague os links das skills listadas acima que apontem para este repositório.

## Decision Cortex

O `decision-cortex` exige um dossiê validado antes de propor mudanças de arquitetura, migrações, features em fluxos existentes ou correções de bugs. O fluxo separa investigação, proposta e auditoria adversarial, e o gate mecânico confere se as evidências citadas existem no disco.

O dossiê fica em `.decisions/<slug>.json` e é validado com:

```sh
python3 ~/.claude/skills/decision-cortex/scripts/verify_dossier.py .decisions/<slug>.json .
```

Cada projeto decide o que versionar: adicione `.decisions/` ao `.gitignore` se os dossiês de trabalho não devem entrar no Git. Depois da implementação, a skill registra a decisão em `docs/decisions/ADR-<slug>.md`.

## Adicionando uma skill nova

1. Crie `skills/<nome>/SKILL.md` com frontmatter contendo `name` e `description`. A descrição é o que o agente usa para decidir quando carregar a skill.
2. Coloque scripts, referências ou templates ao lado do `SKILL.md`. Dê permissão de execução a scripts que serão chamados diretamente.
3. Adicione a skill à tabela deste README.
4. Instale o link com `./install.sh <nome>` e valide o conteúdo como ele será lido pelo agente.
5. Faça commit e push.

Skills que seguem o padrão `SKILL.md` com `name` e `description` são portáveis entre Claude Code e OpenCode.

## Licença

Estas skills são distribuídas sob a [licença MIT](LICENSE).
