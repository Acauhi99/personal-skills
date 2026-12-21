---
name: revisao-de-qualidade
description: Playbooks para verificar código, documentação, dados e artefatos de agente quando a checagem básica do núcleo não basta. Use quando for preciso definir o resultado esperado, executar uma verificação confiável pelo caminho real, testar casos de falha, detectar falsos positivos ou conferir uma entrega integrada antes de concluir.
---

# Revisão de qualidade

O núcleo sempre ativo exige verificar antes de declarar conclusão. Esta skill adiciona o método e os playbooks para escolher uma verificação capaz de detectar o erro relevante sem criar trabalho cerimonial.

A verificação deve ser proporcional: uma mudança trivial pode ter uma única checagem final; uma mudança em fluxo compartilhado, dados ou contrato público precisa cobrir o caminho real, o caso de falha afetado e a integração.

## Loop de verificação

1. **Defina o oráculo antes de olhar a saída.** Registre o resultado esperado a partir do pedido, de um contrato, de uma fonte confiável, de um teste existente ou de um exemplo conhecido. Não derive o esperado apenas do que a implementação produziu.
2. **Escolha a sonda mínima suficiente.** Prefira a verificação mais simples que passe pelo caminho real e consiga falhar quando o comportamento estiver errado. Um mock, um typecheck ou uma inspeção visual podem ser úteis, mas não substituem o comportamento observado quando é ele que está em jogo.
3. **Execute e capture o observado.** Registre o comando ou passo, a entrada, o resultado e o ambiente relevante. Não resuma a saída antes de comparar com o oráculo.
4. **Compare e investigue a divergência.** Se falhar, confirme se a causa é a mudança, o teste, o ambiente ou a expectativa. Corrija o que estiver no escopo e repita a verificação antes de seguir com o trabalho que depende dela.
5. **Ataque a própria verificação.** Pergunte que erro plausível ainda passaria por essa sonda. Se houver um falso positivo provável e barato de excluir, acrescente o caso de falha ou uma checagem independente. Em mudanças de alto impacto, faça uma segunda verificação por caminho ou papel diferente quando disponível.
6. **Verifique a entrega integrada.** Depois de validar as partes, confira o resultado contra o pedido original, incluindo arquivos não intencionais, instruções contraditórias, efeitos colaterais e critérios que ficaram fora do escopo.
7. **Relate o que foi observado.** Informe o que foi verificado, o resultado, o que não pôde ser verificado e qualquer limitação relevante.

## Escolha do playbook

Leia apenas o playbook correspondente ao artefato principal. Se a entrega misturar tipos, leia os necessários e comece pelo que carrega o maior risco.

| Artefato | Playbook | Quando ler |
| --- | --- | --- |
| Código, configuração executável, migração | [`references/code.md`](references/code.md) | A mudança altera comportamento, contrato, persistência ou integração |
| Documentação, guia, README, instruções | [`references/docs.md`](references/docs.md) | O leitor precisa executar, decidir ou entender algo a partir do texto |
| Dados, consulta, relatório, métrica | [`references/data.md`](references/data.md) | O resultado depende de origem, filtros, joins, unidades ou agregação |
| Skill, agente, prompt, configuração de ferramenta | [`references/agent-artifacts.md`](references/agent-artifacts.md) | A entrega muda instruções, ativação, permissões ou ferramentas de um agente |

## Separação de papéis

O mesmo papel que implementou pode se convencer com facilidade de que a verificação cobre o que pretendia. Quando a mudança for de alto impacto, use uma passada independente:

- **Autor da entrega:** declara o oráculo, executa a sonda principal e registra o observado.
- **Verificador adversarial:** recebe o pedido, o oráculo e o resultado, mas tenta produzir um contraexemplo que ainda passe. Se o ambiente suportar subagente em contexto limpo, ele pode fazer essa passada; se não, faça uma rodada separada tentando refutar a própria conclusão.

Não transforme isso em três relatórios. O valor está em separar a expectativa da observação e em tentar quebrar a conclusão.

## Limites e transparência

- Uma verificação parcial sustenta apenas uma conclusão parcial. Diga qual parte ficou coberta.
- Não execute ações destrutivas, pagas ou externas para “testar” sem autorização; prefira ambiente isolado ou dados de teste.
- Se o projeto não tiver como executar a verificação necessária, inspecione o caminho real, declare a limitação e não apresente a inspeção como execução.
- Não repita uma verificação que já falhou sem mudar nada e esperar resultado diferente. Investigue a causa ou reporte o bloqueio.
- Se a falha estiver fora do escopo, registre a evidência e o impacto sem ampliar a tarefa silenciosamente.
