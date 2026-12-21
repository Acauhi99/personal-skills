# Evidências e referências da revisão de PR

Use ao preencher `findings[].evidence` e ao confrontar cada comentário antes da prévia. Cada comentário proposto precisa de pelo menos uma referência que justifique mantê-lo; sem referência, retire.

## Tipos de referência

- **Diff do PR:** a linha do diff, quando o problema está visível nela (typo, contradição interna). Use `kind: "diff"`.
- **Código do repositório ou de dependência:** permalink por commit para o código, ou código-fonte/documentação da dependência na tag da versão do lockfile. Use `kind: "local"` para arquivo do checkout e `kind: "link"` para permalink.
- **Decisão registrada:** PR, issue, revisão ou comentário que registre a decisão, com identificador e data. Use `kind: "record"`.
- **Dado observado:** logs, spans, métricas, dashboards, monitores ou consultas que mostrem o gatilho ou o impacto, com serviço, consulta e janela. Use `kind: "observed-data"`.
- **Documentação oficial:** página do fornecedor da tecnologia (linguagem, banco, cloud, framework) que descreve o comportamento citado, na versão em uso quando houver versões. Use `kind: "official-doc"`.
- **Card:** apenas para violação de critério do card, citando a chave do card; não copie trechos internos longos. Use `kind: "record"`.

Pesquisa genérica na web, blog e fórum não valem como referência para comportamento técnico. O código prova o mecanismo; o gatilho precisa de dado observado quando a pergunta é o que acontece em produção.

## Conferência

Abra cada link e confira que o trecho corresponde ao texto. Confira versão, commit, caminho e linha. Se uma referência contradiz a afirmação, corrija a afirmação; se o gatilho não restar com referência, retire o comentário e registre em `dropped`.

Para dado observado:

- trate contagens parciais como piso (“pelo menos”);
- não leve ao PR dado de cliente, como ID de pedido, código de rastreio, endereço ou link de trace que exponha pessoa;
- cite a consulta e os números agregados;
- se o dado de produção não estiver disponível ou o código ainda não rodar em produção, registre isso na prévia e mantenha o comentário apenas com referência do código/diff/documentação.

## Erros que invalidam a evidência

- link que não abre ou aponta para página inicial em vez do trecho;
- documentação de outra versão sem indicar que se aplica;
- linha citada que não está no diff ou mudou de posição;
- conclusão baseada em suposição sobre produção sem dado observado;
- referência que só confirma parte da afirmação;
- exposição de segredo ou dado pessoal na evidência.
