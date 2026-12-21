# Contexto, convenções e acesso ao repositório

Use antes de ler o diff ou quando o repositório, a conta ou a base do PR não estiverem claros.

## Convenções do repositório

Leia os arquivos aplicáveis antes de julgar o diff:

- `AGENTS.md` e `CLAUDE.md` do repositório e de diretórios relevantes;
- modelos de PR, `CODEOWNERS`, configurações de revisores e guias de contribuição;
- regras por tipo de arquivo, como `.claude/rules/`, `.cursor/rules/`, configurações de lint, formatação e teste;
- exemplos recentes de como o repositório resolve problemas semelhantes.

Confira o estado atual do PR: commits base e de origem, arquivos alterados, revisões, comentários existentes e verificações de CI. Revise o commit mais recente; não use uma branch local desatualizada.

Se o PR estiver baseado na branch de outro PR, compare com a ponta dessa branch e leia descrição e revisões do PR de base. O que já foi discutido e respondido lá não volta como comentário. Registre na prévia os checks que não rodaram porque a base não é a branch principal.

Não altere configuração do repositório para adaptá-la à revisão. Não faça checkout destrutivo, merge, push ou commit.

## Autenticação e conta

Se o repositório responder 404 com a conta ativa do `gh`, isso costuma ser falta de acesso, não repositório inexistente. Confira `gh auth status` e, havendo outra conta logada com acesso, use o token dela somente nos comandos da revisão (`GH_TOKEN=$(gh auth token --user <conta>)`), sem trocar a conta ativa. Informe na prévia a conta que vai enviar a revisão.

## Diff e linhas comentáveis

Obtenha o diff atual do PR para o ledger e para o gate. Use o commit de origem atual, não um diff local. O gate aceita diff unificado e confere que cada achado ativo está em um hunk do lado indicado.

Comentários em linha usam o commit atual, o caminho do arquivo e o número de linha no lado do diff. Não use campos obsoletos de posição no diff. Quando a API devolver campos vazios em uma listagem, consulte o comentário pelo próprio ID para conferir caminho, linha e lado.

## Limites

Esta skill não executa testes por conta própria nem publica antes da prévia. Se o usuário pedir para rodar testes, isso é uma ação separada do pedido de revisão e deve respeitar as regras do projeto.
