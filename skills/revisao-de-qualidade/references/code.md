# Playbook de código

Use para mudança de comportamento, correção de bug, feature, refatoração, migração, configuração executável ou integração.

## Oráculo

Defina o resultado a partir de pelo menos uma destas fontes:

- comportamento pedido ou critério de aceitação;
- contrato público, tipo, schema ou documentação da API;
- teste existente que expressa o comportamento esperado;
- exemplo conhecido ou reprodução do bug.

Se o único oráculo disponível for o código novo, você ainda não tem uma verificação independente. Procure o contrato ou descreva explicitamente a premissa usada.

## Sonda principal

1. Localize o ponto de entrada que o usuário, o chamador ou o sistema realmente percorre. Evite chamar só uma função interna quando o risco está na integração.
2. Execute o caminho alterado com uma entrada representativa. Use o comando, o runner ou o ambiente do projeto, não uma reimplementação da lógica.
3. Confira a saída, o efeito persistido, o evento emitido ou a resposta de rede que prova o comportamento, não apenas o código de saída.
4. Se a mudança afeta um caso de erro, borda, fallback ou caminho em que a ação não deve acontecer, exercite pelo menos um desses casos.
5. Verifique regressão na área diretamente afetada. Rode o teste mais próximo que cobre o contrato alterado antes de ampliar para suítes custosas.

## Verificação proporcional

| Risco da mudança | Cobertura mínima razoável |
| --- | --- |
| Texto, log, valor isolado sem fluxo | Checagem direta que distinga o novo resultado do antigo |
| Lógica local com testes próximos | Teste do caminho de sucesso e do caso de falha afetado |
| Fluxo compartilhado, integração, API ou persistência | Ponto de entrada real, sucesso, falha relevante e regressão adjacente |
| Migração ou mudança irreversível em dados | Ensaio isolado, ida e volta quando aplicável, contagens e amostras antes/depois |

Não substitua comportamento por inspeção estática, typecheck ou teste com mock quando a lógica alterada é justamente a que o mock contorna. Essas checagens podem ser complementares.

## Contraexemplos baratos

Antes de concluir, pergunte o que ainda passaria pela sonda atual:

- entrada vazia, nula, duplicada, muito grande ou fora de ordem;
- repetição, concorrência, timeout, retry ou falha parcial de dependência;
- permissão negada, recurso ausente ou estado já existente;
- compatibilidade com o formato antigo ou com o cliente anterior;
- caso em que a operação não deveria acontecer e acabou acontecendo.

Adicione apenas os casos que tenham relação com a mudança ou com o contrato alterado.

## Falhas comuns de verificação

- testar uma função auxiliar e não o fluxo que a chama;
- declarar sucesso porque o build passou;
- executar um teste que já falhava antes da mudança sem comparar a linha de base;
- mascarar uma dependência externa e concluir que a integração funciona;
- rodar o comando em outro diretório, branch ou ambiente e reportar como se fosse o alvo;
- observar apenas o log de sucesso sem conferir o efeito real;
- deixar artefatos gerados, processos em segundo plano ou dados de teste no ambiente.

## Relato

Informe o comando ou passo executado, o resultado observado, o caso de sucesso e o de falha cobertos, e qualquer parte que ficou sem execução. Um relato curto é suficiente: “teste X passou; reprodução do erro Y passou de 500 para 200 com o mesmo payload; suíte de integração não foi executada porque depende do serviço Z”.
