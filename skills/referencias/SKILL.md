---
name: referencias
description: Aprofunda o contrato de evidência e citação do núcleo para respostas com múltiplas fontes, afirmações dependentes de versão ou data, dados observados, conflitos entre fontes ou inferências. Use quando for preciso classificar a força da evidência, resolver divergências ou montar referências verificáveis; a citação básica já é sempre ativa.
---

# Referências e evidência verificável

O núcleo sempre ativo já exige origem para afirmações relevantes. Esta skill entra quando a resposta precisa de mais rigor: várias fontes, dados observados, versão ou data que mudam o sentido, fontes em conflito, mistura de fato e inferência ou pedido explícito de auditoria.

O protocolo é independente de ferramenta ou tecnologia. Ele classifica a evidência pelo que ela prova, não pelo produto que a armazena. Formatos específicos de uma plataforma pertencem à skill que opera aquela plataforma, não a esta.

## Contrato da resposta

1. Toda afirmação factual relevante tem evidência suficiente para o peso que carrega.
2. O que foi observado, o que uma fonte documenta, o que foi inferido e o que continua sem verificação aparecem separados quando a distinção muda a conclusão.
3. Uma referência aponta para o trecho, dado ou registro que sustenta a afirmação, não apenas para a página inicial ou para a existência do recurso.
4. A referência foi aberta ou consultada na versão, data ou commit aplicável.
5. Quando não houver evidência acessível, a afirmação é omitida ou apresentada com a limitação e o que foi consultado.

## Fluxo

### 1. Inventarie as afirmações

Antes de procurar links, liste o que a resposta vai afirmar e classifique cada item:

| Tipo | O que prova | Evidência típica |
| --- | --- | --- |
| Artefato local | Como algo está definido ou implementado | `caminho:linha` ou saída reproduzível |
| Documentação da fonte | Comportamento ou contrato declarado | Página, seção e versão aplicável |
| Observação | O que aconteceu em uma execução ou consulta | Recurso, consulta, filtro, janela e resultado |
| Registro de decisão | O que foi combinado ou decidido | Identificador, data, autor e trecho do registro |
| Relato do usuário | O que foi pedido ou declarado na conversa | Mensagem, artefato ou anexo identificado |
| Inferência | O que se conclui a partir das evidências acima | Premissas e raciocínio explícitos |

Uma mesma frase pode misturar tipos. Separe a parte observada da parte inferida antes de escolher a referência.

### 2. Escolha a evidência mais direta

Procure primeiro o que prova a afirmação com menor cadeia de intermediários:

1. o artefato ou dado original diretamente relevante;
2. a documentação primária da fonte, na versão ou data aplicável;
3. o registro de decisão ou contrato que define o comportamento esperado;
4. uma fonte secundária que resume ou interpreta a primária.

Fonte secundária ajuda a localizar a primária, mas não a substitui quando a afirmação depende de detalhe técnico, condição, limite ou versão. Consulte `references/evidence-types.md` quando a força da evidência ou a escolha entre fontes não estiver clara.

### 3. Verifique a evidência

Para cada referência candidata:

- abra o trecho exato, não confie no título ou em um resumo;
- confirme a versão, o commit ou a data em que o trecho vale;
- confira se a afirmação é sustentada pelo trecho, e não apenas compatível com ele;
- para dado observado, registre origem, filtros, unidades, agregação e janela;
- para decisão registrada, identifique quem decidiu, quando e se ela substitui uma decisão anterior;
- teste se o link ou caminho ainda resolve.

Se a fonte não estiver acessível, não transforme ausência de evidência em confirmação. Declare o que faltou.

### 4. Resolva conflitos

Quando duas fontes divergirem, não faça uma média nem escolha pelo tom mais convincente. Compare:

- **escopo:** as fontes descrevem o mesmo recurso, versão, ambiente ou período?
- **autoridade:** qual delas é primária ou responsável pelo comportamento em questão?
- **atualidade:** qual foi produzida ou confirmada depois, para o mesmo contexto?
- **especificidade:** qual trata diretamente do caso afirmado?

Se o conflito não se resolver com esses critérios, mostre as duas versões, diga o que cada uma sustenta e qual falta para decidir. Quando uma decisão humana mais recente prevalecer sobre documentação anterior, cite a decisão e registre a divergência.

### 5. Redija a citação

Use o formato que corresponde à forma da evidência, não ao produto onde ela está. Consulte `references/citation-patterns.md` para os padrões e anti padrões.

- **Artefato local:** `caminho/arquivo.ext:linha` ou `linha-fim`.
- **Fonte documental:** título ou seção, versão/data quando aplicável e link direto para o trecho.
- **Observação:** recurso, consulta ou filtro, janela e valores agregados. Não exponha identificadores de cliente ou segredos.
- **Registro de decisão:** identificador, data, autor ou papel e o trecho que contém a decisão.
- **Conversa ou artefato fornecido:** identifique a mensagem, o arquivo ou o trecho consultado.
- **Inferência:** deixe explícito que é uma conclusão e liste as premissas com suas referências.

Quando a plataforma ou o projeto tiver um padrão de link estável, use-o. Se não houver, prefira um localizador que continue apontando para a mesma versão ou commit.

### 6. Passe o gate final

Antes de responder, confira:

- cada afirmação factual relevante tem referência próxima ou uma declaração explícita de limitação;
- toda referência foi aberta, existe e sustenta o trecho citado;
- versão, data, commit, filtros e unidades estão corretos ou explicitamente delimitados;
- inferências estão identificadas e não usam linguagem de fato observado;
- conflitos relevantes foram mostrados, não escondidos;
- nenhuma referência foi inventada, completada de memória ou copiada sem conferir;
- segredos, credenciais e dados pessoais desnecessários não aparecem.

## Modos de saída

- **Resposta normal:** referências inline junto das afirmações, sem transformar a resposta em bibliografia.
- **Auditoria de referências:** quando o usuário pedir para revisar citações, devolva uma tabela com afirmação, evidência encontrada, status (`sustentada`, `parcial`, `não sustentada`, `sem evidência`) e correção necessária.
- **Pesquisa comparativa:** para cada fonte relevante, mostre o que ela sustenta, a versão/data e onde diverge das demais.

Não adicione referências decorativas, fontes que você não consultou ou listas de links sem relação direta com a afirmação.
