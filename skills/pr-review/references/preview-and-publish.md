# Prévia, autorização e publicação

Use depois que o ledger passou no gate `check` e antes de mostrar a prévia, e novamente ao publicar.

## Prévia obrigatória

A prévia é sempre mostrada antes de enviar aprovação ou comentários. Ela deve ser gerada a partir do ledger validado (`verify_review.py preview <ledger>`) e incluir:

1. **Comentários propostos:** arquivo, linha do diff, lado e texto exato de cada comentário, com referências e código sugerido.
2. **Confronto dos comentários:** tabela por achado com referências, ataque adversarial, resolução e status (`keep`, `rewritten`, `dropped`). Para retirado, o que foi procurado e não encontrado.
3. **Aderência ao card:** card e épica lidos com links, ou motivo de não haver card; tabela com item do contrato, status (`met`, `partial`, `missing`, `deferred`), evidência no diff e fonte no card; divergências entre descrição e comentários; mudanças fora de escopo.
4. **Padrão e cobertura:** se o diff segue as regras do repositório; cada desvio com arquivo/linha, regra e se é novo ou herdado; restrições e decisões de simplicidade, inclusive casos que não viraram comentário; tabela com comportamento, teste de sucesso, teste de falha e lacuna.
5. **Envio proposto:** conta revisora, ação, texto geral exato e IDs dos comentários.

Informe se não há achados acionáveis. Nesse caso, a ação será somente aprovação, sem texto geral e sem comentários no PR. Com achados, o texto geral exato é `Mais detalhes nos comentários.`

Depois da prévia, pare e aguarde autorização explícita do usuário para enviar exatamente aquela revisão. Um pedido anterior para revisar, aprovar ou comentar não substitui essa etapa. Nunca publique comentários não apresentados ou desatualizados.

## Autorização vinculada ao commit

Após a autorização, atualize o ledger:

- `preview.shown = true`
- `preview.approved = true`
- `preview.head_sha` igual ao `head_sha` mostrado

Depois confira o estado atual do PR e rode o gate `publish` com o diff e o commit atuais. Se o commit de origem mudou depois da prévia, o gate deve falhar; confira o diff afetado, atualize o ledger e mostre nova prévia antes de enviar.

## Política de envio

- **Sem achados acionáveis:** envie `APPROVE`, sem texto e sem comentários.
- **Com um ou mais achados:** envie `APPROVE` com os comentários em linha apresentados na prévia e o texto geral exato `Mais detalhes nos comentários.` Não use `REQUEST_CHANGES`, a menos que o usuário altere explicitamente essa política.
- **PR do próprio usuário:** o GitHub não aceita `APPROVE` do autor. Avise na prévia; sem achados, não envie nada; com achados, ofereça enviar os comentários como `COMMENT` e só faça se autorizado.

Verifique novamente o estado do PR imediatamente antes do envio. Se o PR já tiver sido mesclado ou fechado, não envie aprovação retroativa. Explique que a aprovação já não pode afetar o PR e publique os comentários apresentados na prévia somente se ainda forem úteis e o usuário tiver autorizado.

## Como publicar

Prefira enviar uma única revisão com os comentários autorizados e o evento de revisão. Para comentários em linha, use o commit atual e os campos de caminho, linha e lado do diff aceitos pela API; não use campos obsoletos de posição no diff.

## Depois de publicar

Verifique o estado da revisão, o commit, o texto geral e o caminho, a linha e o texto de cada comentário. Para linha e lado, consulte o comentário pelo próprio ID, porque a listagem de comentários da revisão pode devolver esses campos vazios. Se o resultado for incerto, consulte o sistema antes de tentar novamente para evitar duplicatas.

## Resposta final

Mantenha o relatório curto. Inclua link para a revisão ou comentários enviados. Informe se o PR foi aprovado, se comentários foram publicados e se alguma mudança de estado impediu a aprovação. Quando não houver comentários, diga apenas que a revisão foi aprovada, sem acrescentar comentário geral ao PR.
