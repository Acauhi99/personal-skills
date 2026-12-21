# Playbook de artefatos de agente

Use para skill, prompt, agente, instruções persistentes, configuração de ferramenta, plugin ou automação que altere o comportamento de um agente.

## Oráculo

Defina o comportamento que o artefato deve produzir:

- em que pedidos ele deve ativar e em quais não deve;
- qual parte precisa ficar sempre disponível e qual pode carregar sob demanda;
- quais ações são permitidas sem confirmação e quais exigem prévia ou autorização;
- qual saída ou efeito observável prova que funcionou.

## Sonda principal

1. **Valide a estrutura.** Confira nome, descrição, campos de frontmatter, caminhos de arquivos de apoio, links e permissões. Verifique se a descrição contém o que a skill faz e quando deve ser usada.
2. **Teste a descoberta e a ativação.** Em sessão nova, confirme que o artefato aparece e que a descrição o distingue dos vizinhos. Teste pelo menos um pedido que deve ativá-lo e um que não deve. Para regra que precisa valer em toda sessão, confirme que o carregamento é pela camada persistente, não pelo corpo de uma skill.
3. **Teste o caminho de execução.** Simule o pedido real e observe se o agente carrega as referências certas, executa o gate e não pula o checkpoint humano. Não valide apenas o texto do arquivo: valide o comportamento que ele produz.
4. **Teste o caso de recusa e o limite.** Verifique se a skill não dispara quando deveria ser explícita, se não publica sem autorização, se não inventa evidência e se não usa caminhos absolutos que quebram em outra instalação.
5. **Teste instalação, atualização e remoção.** Instale em um ambiente temporário, verifique links e blocos gerenciados, rode de novo para confirmar idempotência, simule conflito e remova sem apagar conteúdo real. Em configuração que altera instruções globais, confirme que o fallback ou as regras existentes não foram perdidos.
6. **Verifique o custo de contexto.** Meça o que fica sempre carregado e o que só entra sob demanda. Conteúdo que só importa para uma tarefa específica não deve morar na camada sempre ativa.

## Avaliação de qualidade

Separe duas perguntas:

- **Ativação:** o artefato foi carregado nos pedidos certos e evitado nos errados? Compare com uma execução sem ele quando isso for possível.
- **Comportamento:** quando carregado, ele seguiu as regras, preservou evidências e produziu o resultado esperado? Inclua cenários em que o caminho fácil seria violar uma garantia.

Um teste que só confirma que o texto existe não verifica o artefato. Registre os cenários usados, o que foi observado e qualquer parte que só foi possível avaliar por inspeção.

## Falhas comuns

- colocar procedimento longo em instrução sempre ativa;
- depender de descrição vaga ou que se sobrepõe a outra skill;
- usar campo de frontmatter específico de uma plataforma sem saber como a outra o interpreta;
- apontar para arquivo de apoio que não existe após instalar em outro diretório;
- permitir ativação automática de fluxo com efeito externo;
- remover uma regra antiga antes de transferir as nuances que ela carregava;
- testar só o caminho de sucesso e não o conflito, o dry-run ou a remoção.

## Relato

Informe a estrutura validada, os cenários de ativação e comportamento testados, o resultado da instalação e os limites. Se parte da avaliação depende de julgamento em sessão real, diga quais cenários foram executados e quais ficaram como roteiro.
