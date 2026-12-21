# Playbook de reescrita

Use junto com o catálogo de padrões quando a revisão envolver cortar detalhe, controlar exemplos, padronizar terminologia, ajustar ritmo ou reorganizar parágrafos.

## Corte por necessidade

Classifique cada detalhe como necessário, útil, lateral ou ornamental. Mantenha necessário; mantenha útil quando o custo de leitura for baixo; remova lateral e ornamental salvo pedido de profundidade.

Pare de explicar quando o leitor já tiver:

- o conceito necessário;
- a ação que deve executar;
- as restrições que alteram essa ação;
- os modos de falha mais prováveis e relevantes.

Detalhes de implementação, histórico, alternativas, analogias e casos raros só entram quando mudam a decisão do leitor ou foram solicitados. Não abra uma explicação de segunda ordem apenas porque existe conhecimento disponível sobre o assunto.

## Ordem dos exemplos

Quando adicionar um exemplo:

1. apresente primeiro a regra ou ideia;
2. use o menor exemplo que demonstre o ponto;
3. não introduza conceitos novos sem necessidade;
4. não explique novamente o exemplo se o resultado já for evidente.

## Terminologia

Quando dois termos puderem ser confundidos, escolha um termo canônico, defina-o na primeira ocorrência se necessário e reutilize o mesmo termo. Não alterne sinônimos apenas para evitar repetição: em documentação técnica, repetição controlada é preferível a variação lexical que embaralha o significado.

Evite `componente`, `processo`, `recurso`, `item`, `módulo`, `sistema` ou `serviço` se houver um nome mais exato no contexto. Não simplifique o vocabulário técnico correto; simplifique a frase ao redor dele.

## Ritmo

Ritmo não é ornamentação. Depois das edições, faça uma passada de leitura:

- varie naturalmente frases curtas e médias;
- use frases curtas para afirmações, limites e consequências importantes;
- use frases mais longas quando a relação entre as partes precisa ficar visível;
- evite várias frases seguidas com o mesmo tamanho ou a mesma abertura;
- quebre períodos que carregam mais de uma relação lógica importante;
- una frases curtas quando a leitura ficar picotada.

Leia o parágrafo como uma sequência: ele deve avançar, não marchar. Evite uniformizar todas as frases em um único comprimento.

## Um tópico por parágrafo

Cada parágrafo deve ter uma função reconhecível: ideia ou regra; explicação necessária; consequência ou exemplo, se necessário. Ao revisar, identifique a ideia central, mova ou remova frases de outro tópico, não antecipe explicação que terá seção própria e não use o final do parágrafo para abrir assunto novo.

Não force a mesma estrutura em todos os parágrafos.

## Estrutura do documento

- Títulos devem ajudar a localizar informação, não decorar o texto.
- Uma introdução deve dizer o que o documento é ou permitir uma decisão, não apenas anunciar seções.
- Listas servem para itens paralelos, passos ou comparações; prosa serve para relações e justificativas.
- Tabelas servem para comparar campos em linhas; não escondem exceções ou nuances que precisam de explicação.
- Um exemplo de código deve ser o menor que representa o contrato e deve continuar consistente com o texto e executável no contexto indicado.
- Documentação normativa deve preservar o grau de obrigação: MUST/SHOULD/MAY ou equivalentes locais não são intercambiáveis.

## Nível de detalhe

O texto está no ponto quando o leitor tem o conceito necessário, a ação que deve executar, as restrições que alteram essa ação e os modos de falha prováveis e relevantes. Não continue explicando só porque ainda há conhecimento disponível.

## Checklist final

- O significado técnico foi preservado?
- Atores, condições e relações causais estão explícitos?
- Todo pronome tem referente óbvio?
- Termos genéricos podem ser trocados pelo nome exato do elemento?
- Cada parágrafo serve ao objetivo do documento?
- Há explicação correta, mas irrelevante para a tarefa atual?
- Há nominalizações que podem virar verbos, qualificadores sem função ou frases introdutórias removíveis?
- As frases têm variação natural de comprimento e abertura, sem ficar picotadas?
- Cada exemplo resolve uma dúvida concreta e é menor do que a explicação que substitui?
- Nenhuma afirmação nova foi introduzida sem fonte?
