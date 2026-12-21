---
name: documentation-de-slop
description: Revisa, audita ou reescreve documentação técnica para remover escrita genérica ou artificial, ambiguidade e excesso de explicação sem perder precisão. Use ao revisar README, ADR, RFC, guia, tutorial, comentário explicativo ou texto de engenharia; preserva fatos, invariantes técnicos, voz do autor e aplica um gate de preservação quando edita arquivos.
---

# Documentation De-Slop

Use esta skill para revisar, auditar ou reescrever documentação técnica, READMEs, ADRs, RFCs, guias, tutoriais, comentários explicativos e textos de engenharia.

O objetivo não é “enganar detector de IA”. O objetivo é produzir documentação melhor: específica, precisa, econômica e natural. O núcleo sempre ativo continua valendo: nenhuma melhoria de estilo justifica inventar fato, mudar um número sem fonte ou remover uma condição necessária.

## Limiar para editar

Revisar não implica editar. A revisão pode concluir que o texto já atende ao objetivo.

Edite quando encontrar um problema concreto que afete a compreensão ou o uso do documento:

- erro factual ou técnico;
- contradição entre trechos ou documentos;
- ambiguidade que possa levar o leitor a uma interpretação ou ação errada;
- informação necessária que esteja faltando;
- repetição que dificulte encontrar ou entender a informação.

Preferência de estilo, troca de palavra ou frase que “soaria melhor” não justifica edição por si só. Mude estilo quando o usuário pedir polimento ou quando a redação atual dificultar materialmente a compreensão. Preserve a voz do autor e não mude escopo, compromissos, datas, critérios ou planos para resolver uma inconsistência. Se a intenção não estiver clara, aponte a divergência e peça a decisão.

Se nenhum problema atingir o limiar, deixe os arquivos intactos e diga que a revisão não encontrou mudanças necessárias. Não invente alterações para demonstrar trabalho.

## Modos

- **Revisar (padrão):** edita o que passa do limiar, preserva o resto e valida o resultado.
- **Auditar:** não edita; devolve achados por impacto com evidência e correção sugerida. Use quando o usuário pedir diagnóstico, revisão comentada ou diff sem alteração.
- **Reescrever:** reestrutura quando o usuário pedir reescrita ou quando a organização atual impede a compreensão e ajustes pontuais não resolvem. Preserve o mesmo contrato de fatos e invariantes.

## Fluxo

### 1. Inventarie antes de editar

Identifique, a partir do documento e do contexto disponível:

- **objetivo e audiência:** o que o leitor precisa entender, decidir ou executar;
- **afirmações factuais:** cada dado técnico, número, versão, comportamento, relação causal e norma;
- **evidências:** para cada afirmação, a fonte no projeto, na documentação aplicável, nos dados ou no próprio documento;
- **invariantes técnicos:** nomes de APIs, classes, métodos, flags, comandos, arquivos, valores, limites, unidades, versões, condições, exceções, palavras normativas e exemplos que fazem parte do contrato;
- **voz e intenção:** tom, nível de detalhe, decisões editoriais que não são problemas a corrigir;
- **problemas acima do limiar:** o que motiva a edição.

Se a afirmação for falsa ou não sustentada e houver fonte acessível, verifique antes de reescrever. Se não houver contexto suficiente para resolver uma ambiguidade factual, preserve a incerteza de forma explícita em vez de adivinhar. Nunca invente requisitos, comportamento, números ou referências para preencher lacunas.

### 2. Decida o que muda

Classifique cada trecho como necessário, útil, lateral ou ornamental:

- **necessário:** sem ele, o leitor interpreta ou executa algo incorretamente;
- **útil:** reduz uma dúvida provável com pouco custo de leitura;
- **lateral:** correto, mas não serve ao objetivo atual;
- **ornamental:** existe para parecer completo ou sofisticado.

Mantenha o necessário, mantenha o útil quando o custo for baixo e remova lateral ou ornamental salvo pedido de profundidade. Em revisão de arquivo, registre as remoções materiais para a leitura adversarial.

### 3. Edite com a referência certa

- Para diagnosticar linguagem vaga, inflada, nominalizações, transições vazias, paralelismos artificiais e estrutura mecânica, leia [`references/slop-patterns.md`](references/slop-patterns.md). Os padrões são sinais para revisão, não uma lista proibida.
- Para cortar detalhe, controlar exemplos, fixar terminologia, ajustar ritmo e manter um tópico por parágrafo, leia [`references/rewrite-playbook.md`](references/rewrite-playbook.md).
- Para imitar o estilo de textos escritos pelo próprio usuário, leia [`references/author-profile.md`](references/author-profile.md) somente quando houver amostras ou preferências declaradas.

Prioridades em caso de conflito: preservar o significado técnico, eliminar ambiguidade, remover o que não ajuda o leitor, usar linguagem direta, manter ritmo natural, adicionar exemplo apenas quando resolver dúvida real. Precisão vence concisão; clareza vence elegância.

### 4. Faça a leitura adversarial

Depois de editar, leia a versão nova como se não conhecesse a investigação. Tente refutar a revisão:

- alguma frase agora admite outra interpretação técnica razoável?
- algum ator, condição, exceção, unidade ou consequência desapareceu?
- algum pronome perdeu referente?
- algum exemplo ficou executável mas incoerente com o texto, ou coerente mas impossível de executar?
- algum número, comando, identificador ou termo normativo mudou de valor ou de grau?
- alguma informação útil foi cortada só para encurtar?
- a estrutura ficou picotada ou mecânica depois dos cortes?
- o texto introduziu afirmação que o original não sustentava?

Em documentos longos, contratos públicos ou textos com muitos dados, use uma passada independente quando o ambiente suportar subagente em contexto limpo, entregando apenas objetivo, original e revisão. Caso contrário, faça a leitura em uma rodada separada, sem consultar o raciocínio da edição.

### 5. Passe o gate mecânico

Quando a revisão for sobre arquivos, compare o original e a versão final antes de apresentar o resultado. Salve uma cópia temporária do original antes de editá-lo ou use a versão versionada de base quando ela existir. O script fica em `scripts/verify_doc.py` no diretório desta skill:

```sh
python3 <dir-da-skill>/scripts/verify_doc.py preserve <original> <revisao>
python3 <dir-da-skill>/scripts/verify_doc.py refs <revisao> --path-refs --root <raiz-do-projeto>
```

O primeiro comando sinaliza quantidades, termos normativos, URLs e trechos em código inline que existiam no original e desapareceram. Quantidades, normas e URLs removidas são erro; código inline removido é aviso, porque um exemplo redundante pode sair legitimamente. O segundo confere links locais e referências `caminho:linha`.

- Não contorne um erro sem revisar: restaure o invariante ou prove que a fonte autoriza a mudança.
- Se a remoção for intencional, registre o motivo e rode novamente com `--allow-dropped TOKEN` apenas para aquele token.
- Avisos de código inline exigem leitura; se o código fez parte de uma remoção legítima, aceite o aviso. Use `--strict-code` quando todo trecho inline for contrato.
- Se o script não puder rodar, faça a mesma comparação manualmente e declare a limitação.

Em revisão de texto inline, sem arquivos, aplique a mesma comparação entre original e texto final antes de responder.

### 6. Apresente o resultado

- **Arquivos editados:** edite os arquivos e informe brevemente o que mudou e o que foi verificado. Não despeje o texto inteiro de volta se o usuário já vai ver o diff.
- **Texto inline:** devolva apenas o texto revisado, salvo pedido de diagnóstico, diff, justificativa ou revisão comentada.
- **Auditoria:** organize os achados por impacto: risco técnico ou ambiguidade; excesso de informação; linguagem vaga ou inflada; ritmo e estrutura; formatação. Cada achado aponta o trecho, o problema e a correção sugerida.
- **Sem alterações necessárias:** diga isso e deixe os arquivos intactos.
- Se você usou `--allow-dropped` ou não conseguiu rodar o gate, informe isso na resposta.

## Proibições

Não adicionar elogios, frases de importância sem efeito concreto, conclusões por hábito, exemplos de conceitos óbvios, contexto histórico sem utilidade, requisitos inventados ou tom promocional e professoral. Não transformar toda prosa em lista nem toda lista em prosa, trocar termo técnico correto por equivalente vago, substituir palavra “de IA” por sinônimo raro, remover nuance para encurtar ou uniformizar o tamanho das frases.

## Regra de ouro

A revisão está pronta quando o texto parece ter sido escrito por alguém que entende o assunto, sabe exatamente o que quer comunicar e para assim que comunicou.
