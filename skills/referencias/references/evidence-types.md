# Tipos de evidência e força da evidência

Use este arquivo quando a classificação da afirmação ou a escolha da fonte não estiver óbvia.

## O que cada tipo sustenta

### Artefato local

Prova o que está definido, escrito ou configurado em um estado específico do projeto.

- Use para comportamento implementado, texto de configuração, contrato declarado em código, conteúdo de documento.
- Cite `caminho:linha` ou `caminho:linha-fim`.
- O arquivo prova o mecanismo, não que ele foi executado nem que está ativo em produção.
- Se o estado muda com frequência, inclua commit, branch ou data quando isso importar para a conclusão.

### Documentação da fonte

Prova o comportamento ou contrato que a própria fonte declara.

- Use para sintaxe, limites, opções, garantias e mudanças de versão.
- Confira a versão aplicável; documentação da versão atual não prova comportamento de uma versão antiga.
- Cite página, seção e link direto. Se a página for dinâmica ou sem versão, registre a data de consulta.
- Documentação pode estar errada ou desatualizada em relação ao comportamento observado. Quando a afirmação depender disso, prefira uma observação reproduzível e registre a divergência.

### Observação

Prova o que aconteceu em uma execução, consulta ou medição delimitada.

- Use para resultado real, frequência, erro reproduzido, latência, volume ou estado de um recurso.
- Registre origem, consulta ou comando, filtros, unidades, agregação e janela.
- Uma observação pontual não prova comportamento geral. Delimite o escopo ou apresente como exemplo.
- Para dados sensíveis, mostre apenas agregados e a consulta; não copie identificadores desnecessários.

### Registro de decisão

Prova o que foi combinado, aprovado ou decidido por alguém com autoridade para isso.

- Use para escopo, critério combinado depois da descrição inicial, exceção aprovada ou mudança de prioridade.
- Cite identificador, data, autor ou papel e o trecho que contém a decisão.
- Verifique se o registro é a decisão vigente; um comentário antigo pode ter sido substituído.
- Uma declaração sobre uma decisão não é a decisão. Se só existir a declaração, cite-a como declaração e diga que o registro não foi encontrado.

### Relato do usuário

Prova o que o usuário pediu, forneceu ou afirmou naquela conversa.

- Use para requisitos, restrições, preferências e dados fornecidos manualmente.
- Identifique a mensagem, o arquivo ou o trecho.
- Não trate uma suposição do usuário sobre o sistema como fato verificado; se ela for premissa da resposta, separe o que foi assumido do que foi conferido.

### Inferência

Não é uma fonte nova; é uma conclusão construída a partir de outras evidências.

- Deixe claro que é inferência.
- Liste as premissas com suas referências e diga o que falta para transformá-la em fato observado.
- Se a inferência for central para uma decisão, tente uma verificação barata que a confirme ou refute.

## Escolha entre fontes

Quando duas fontes servem, prefira a que sustenta a afirmação com menos intermediários e mais aplicabilidade ao caso:

| Critério | Pergunta |
| --- | --- |
| Escopo | Trata do mesmo componente, versão, ambiente e período? |
| Autoridade | É a fonte responsável pelo comportamento ou apenas descreve de fora? |
| Atualidade | Foi confirmada depois, para o mesmo contexto? |
| Especificidade | Trata do caso concreto ou de uma regra genérica? |
| Reprodutibilidade | Outra pessoa consegue localizar o mesmo trecho ou repetir a observação? |

Documentação da fonte costuma vencer um resumo secundário. Observação reproduzível costuma vencer documentação genérica quando a pergunta é sobre o que realmente acontece. Decisão registrada por quem tem autoridade vence documentação anterior sobre o que deve ser feito, desde que seja a decisão vigente.

## Quando a evidência é insuficiente

- **Fonte inacessível:** diga qual fonte faltou, o que foi tentado e o que a resposta assume sem ela.
- **Fonte contraditória:** mostre as duas e o que cada uma sustenta; não oculte a divergência para dar uma resposta única.
- **Fonte desatualizada:** registre a data ou versão e o limite da conclusão.
- **Amostra pequena ou parcial:** não generalize. Descreva o que a amostra mostra e o que não permite concluir.
- **Nenhuma fonte:** omita a afirmação ou apresente-a como hipótese explicitamente não verificada.
