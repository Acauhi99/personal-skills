# Catálogo de sinais de slop

Use ao diagnosticar linguagem genérica, artificial ou inflada. Os padrões são sinais para revisão, não uma blacklist mecânica. Não substitua uma palavra por sinônimo; pergunte primeiro se a palavra ou a frase é necessária.

## Importância inflada

Frases que declaram importância sem explicar efeito concreto. Sinais: “desempenha um papel crucial”, “é fundamental”, “representa uma mudança significativa”, “destaca a importância de”, “reflete um cenário mais amplo”, “marca um ponto de virada”, “é essencial para garantir”.

Antes: “O cache desempenha um papel crucial na melhoria da performance da aplicação.”

Depois: “O cache reduz leituras repetidas no banco de dados.”

## Análise superficial adicionada ao fato

Comentários que interpretam uma frase já clara sem acrescentar informação verificável. Sinais: “demonstrando...”, “destacando...”, “reforçando...”, “evidenciando...”, “contribuindo para...”, “garantindo...”, “permitindo uma experiência mais robusta”.

Antes: “O worker processa até 20 jobs em paralelo, garantindo maior eficiência e escalabilidade.”

Depois: “O worker processa até 20 jobs em paralelo. Acima desse limite, os jobs aguardam na fila.”

Mantenha a consequência apenas quando ela for importante e específica.

## Relações vagas

Troque associações vagas por relações explícitas. Evite “está relacionado a”, “está associado a”, “tem conexão com”, “interage com” quando o tipo de interação pode ser nomeado, e “impacta” quando o efeito pode ser descrito.

Antes: “O gateway está relacionado ao processo de autenticação.”

Depois: “O gateway valida o token antes de encaminhar a requisição.”

## Atores ocultos e voz passiva desnecessária

Deixe claro quem executa a ação. Use voz passiva quando o ator for irrelevante ou quando o objeto for deliberadamente o foco.

Antes: “O token é validado antes que a requisição seja processada.”

Depois: “O gateway valida o token antes de encaminhar a requisição ao serviço.”

## Pronomes ambíguos

Evite `isso`, `isto`, `ele`, `ela`, `eles`, `elas`, `que` ou equivalentes quando houver mais de um referente plausível. Repita o substantivo quando a repetição remover ambiguidade.

Antes: “O serviço atualiza o cache depois de chamar o worker. Isso pode falhar se estiver indisponível.”

Depois: “O serviço atualiza o cache depois de chamar o worker. Se o worker estiver indisponível, a chamada falha.”

## Nominalizações e verbos fracos

Prefira verbos que descrevam a ação.

Antes: “A configuração realiza a definição do timeout.”
Depois: “A configuração define o timeout.”

Antes: “A função é responsável pela realização da validação do payload.”
Depois: “A função valida o payload.”

## Transições e frases de preenchimento

Remova transições sem relação lógica real. Revise “além disso” repetido, “nesse contexto”, “dessa forma”, “com isso”, “é importante ressaltar”, “vale destacar”, “cabe observar”, “em suma”, “em última análise”, “de maneira geral”. Uma transição deve indicar contraste, causa, consequência, sequência ou condição.

## Paralelismos formulaicos

Revise “não apenas X, mas também Y”, “não é X, é Y”, sequências artificiais de três itens e três adjetivos ou benefícios apenas para criar cadência. Não remova paralelismo quando ele melhora uma lista ou expõe estrutura real do sistema.

## Vocabulário genérico de IA

Suspeite do acúmulo de palavras abstratas e promocionais: robusto, abrangente, crucial, cenário, potencializar, fomentar, destacar, evidenciar, intrínseco, intricado, explorar profundamente, dinâmico, seamless, showcase, valuable insights.

Não troque automaticamente por sinônimos. Muitas vezes a melhor revisão é remover a qualificação e descrever o comportamento concreto.

## Estrutura excessivamente mecânica

Evite impor estrutura editorial onde o conteúdo não precisa. Sinais: introdução que anuncia o que virá; seção “Principais pontos” repetindo o texto; conclusão que resume o que acabou de ser dito; “Desafios e perspectivas futuras” sem necessidade; excesso de headings para blocos curtos; listas com `**Rótulo:** explicação` quando prosa simples seria legível; negrito em termos comuns.

A estrutura deve refletir a informação, não um template de resposta.

## Exemplos de preenchimento

Um exemplo entra apenas se a ideia for abstrata, houver mais de uma interpretação, o comportamento for contraintuitivo, existir um edge case relevante ou o leitor precisar ver sintaxe ou sequência concreta.

Antes: “Use timeout para limitar a duração da requisição. Por exemplo, um timeout limita a duração da requisição para que ela não dure para sempre.”

Depois: “Use timeout para limitar a duração da requisição. Por exemplo, `timeout: 5s` cancela a operação se ela não terminar em cinco segundos.”

## Conclusões e recapitulações

Remova a conclusão que só repete o texto, o resumo automático do que acabou de ser explicado e a seção de futuro quando o conteúdo não pede isso. Um fechamento útil traz consequência, limite ou próximo passo que ainda não estava dito.
