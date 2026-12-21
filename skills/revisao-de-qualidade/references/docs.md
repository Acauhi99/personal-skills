# Playbook de documentação

Use para README, guia, tutorial, runbook, referência, ADR, comentário explicativo ou qualquer texto do qual alguém vá executar, decidir ou aprender algo.

## Oráculo

O resultado esperado é o que o leitor consegue fazer ou entender depois de seguir o documento. Defina o leitor e a tarefa antes de revisar:

- quem lê e o que já sabe;
- qual ação ou decisão o documento deve permitir;
- quais pré-condições, versões e restrições alteram essa ação.

## Sonda principal

1. **Siga como leitor.** Leia na ordem em que o documento será usado, sem completar mentalmente lacunas com o que você já sabe do projeto.
2. **Execute os comandos e exemplos quando viáveis.** Use um ambiente ou diretório temporário quando a execução puder alterar estado. Confira a saída descrita, não só se o comando existe.
3. **Confira cada afirmação factual ou técnica com a fonte.** Para comportamento de sistema, use código, configuração, documentação da versão aplicável ou execução; para números e prazos, use a fonte que os define.
4. **Verifique os caminhos e links.** Arquivos, imagens, âncoras, diretórios e referências citados precisam existir no estado atual. Links externos devem apontar para o trecho ou página pretendida.
5. **Procure contradições e ambiguidades materiais.** Compare seções entre si, com o código e com documentos vizinhos. Teste se uma frase admite duas interpretações que levariam a ações diferentes.
6. **Confira o que ficou de fora.** Uma instrução pode estar correta e ainda faltar uma pré-condição, um efeito colateral, um caso de erro ou uma forma de desfazer a ação.

Para cópia de instruções em um agente, simule o texto como ele será lido: comandos, blocos de código, caminhos relativos e referências a outros arquivos. Um exemplo que só funciona no diretório errado não está verificado.

## Verificação de texto que muda fatos

Quando a tarefa for revisar ou reescrever documentação, confirme que:

- nomes de comandos, APIs, flags, arquivos, configurações e identificadores permanecem corretos;
- números, versões, unidades, limites e datas não mudaram sem fonte;
- condições, exceções, requisitos e relações causais continuam explícitos;
- exemplos de código continuam executáveis e coerentes com o texto ao redor;
- palavras normativas mantêm o mesmo grau de obrigação;
- o texto revisado não introduziu afirmação que o original não sustentava;
- referências e links continuam resolvendo para o destino pretendido.

Use o gate da skill `documentation-de-slop` quando ela estiver disponível e a revisão for sobre arquivos. Se o gate não se aplicar, faça a mesma comparação manualmente.

## Limites

- Não altere datas, compromissos, critérios ou decisões para resolver uma inconsistência sem quem decide.
- Se uma instrução externa puder mudar entre a leitura e a execução, registre a versão ou a data consultada.
- Se não for possível executar um exemplo, diga isso e diferencie inspeção de execução.
- Para documentos que geram consequências financeiras, de segurança ou de dados, verifique também o playbook do domínio afetado.

## Relato

Informe quais instruções ou exemplos foram seguidos, o que foi conferido na fonte, os problemas encontrados e qualquer parte não executada. Para uma revisão pequena, basta dizer o que foi confirmado e a limitação principal.
