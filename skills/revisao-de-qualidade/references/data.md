# Playbook de dados

Use para consulta, relatório, métrica, planilha, agregação, migração de dados ou interpretação de um conjunto de resultados.

## Oráculo

Antes de interpretar o resultado, defina:

- a pergunta que os dados devem responder;
- a população ou o período incluído e o que fica fora;
- a unidade de cada número (contagem, taxa, moeda, duração, percentual);
- a granularidade e o grão de cada linha;
- o total ou a amostra que serve de referência.

## Sonda principal

1. **Rastreie a origem.** Identifique de qual fonte, tabela, arquivo, consulta ou evento os dados vêm e qual versão ou janela foi usada.
2. **Confira filtros e joins.** Verifique condições de inclusão e exclusão, duplicação por join, linhas sem correspondência, exclusão de nulos e recorte temporal. Um filtro errado pode produzir um número consistente e falso.
3. **Confira unidades e agregações.** Verifique se médias, medianas, percentuais e somas usam o denominador correto; se o período é comparável; se há valores nulos, parciais ou duplicados; se estações, moedas ou fusos foram misturados.
4. **Compare com a fonte.** Antes de interpretar, confira uma amostra linha a linha e pelo menos um total, contagem ou distribuição contra a origem ou contra uma consulta independente.
5. **Procure o erro que ainda passaria.** Perguntas úteis: o total fecha? A soma das partes bate com o todo? Um registro claramente fora do recorte aparece ou desaparece como deveria? O resultado muda se eu inverter a ordem, trocar o período ou excluir duplicatas? O que aconteceria se a fonte estivesse vazia?
6. **Delimite a conclusão.** Distinga o que os dados mostram do que você acha que explicam. Correlação, ausência de registro e amostra pequena não provam causalidade nem cobertura completa.

## Verificações por tipo de entrega

- **Consulta ou script:** execute pelo ponto de entrada usado por quem consome o resultado; confira contagem de linhas, colunas, filtros e amostra.
- **Planilha ou relatório:** confira fórmulas, intervalos, totais, subtotais, ordenação e células fora do intervalo esperado; compare um recorte com a fonte.
- **Métrica ou painel:** confira definição, unidade, denominador, filtro de ambiente e janela; verifique se o gráfico e o número usam o mesmo recorte.
- **Migração de dados:** ensaie em volume ou ambiente isolado, compare contagens e amostras antes e depois, verifique ida e volta quando aplicável e preserve o caminho de recuperação.

## Falhas comuns

- contar linhas depois de um join que multiplicou registros;
- comparar períodos de tamanhos diferentes sem normalizar;
- apresentar percentual sem informar o denominador;
- somar valores que já estão agregados;
- tratar valor ausente como zero;
- confiar em cache, amostra desatualizada ou painel sem saber quando foi atualizado;
- expor identificadores pessoais ou dados sensíveis em exemplos e anexos;
- concluir uma causa a partir de uma diferença que ainda pode ser ruído ou viés de seleção.

## Relato

Informe a origem, o recorte, a verificação feita e o resultado observado. Exemplo: “consulta X sobre a tabela Y, janela de 30 dias; 1.200 linhas na origem, 1.200 após o filtro, total de 480 comparado com a consulta independente; sem duplicatas por chave”. Se só uma amostra foi conferida, diga qual e por quê.
