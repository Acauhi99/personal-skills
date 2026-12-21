# Ledger da revisão

O ledger é um JSON temporário fora do repositório do PR. Ele existe para que prévia, ataque adversarial, autorização e publicação usem os mesmos dados.

## Estrutura

```json
{
  "schema_version": 1,
  "repository": "owner/repo",
  "pr": 123,
  "head_sha": "0123456789abcdef0123456789abcdef01234567",
  "base_ref": "main",
  "reviewer_login": "conta-que-vai-publicar",
  "self_pr": false,
  "card": {"key": "LOG-123", "url": "https://..."},
  "scope": [
    {"item": "critério do card", "status": "met|partial|missing|deferred", "evidence": "diff ou ausência"}
  ],
  "findings": [
    {
      "id": "F1",
      "status": "keep|rewritten|dropped",
      "path": "src/arquivo.ts",
      "line": 42,
      "side": "RIGHT|LEFT",
      "body": "texto exato do comentário ou null se dropped",
      "evidence": [
        {"kind": "diff|local|link|record|observed-data|official-doc", "locator": "...", "detail": "..."}
      ],
      "red_team": {"attack": "como o achado foi atacado", "resolution": "por que ficou, mudou ou saiu"}
    }
  ],
  "tests": [
    {"behavior": "comportamento", "success": "teste feliz", "failure": "teste de falha", "gap": ""}
  ],
  "preview": {"shown": false, "head_sha": "", "approved": false},
  "publication": {
    "action": "approve|comment|none",
    "general_body": "",
    "comment_ids": []
  }
}
```

Para um exemplo válido, rode `verify_review.py example`.

## Campos que o gate valida

- `findings[].status`: `keep` e `rewritten` entram em `publication.comment_ids`; `dropped` não pode ter `body` e permanece no ledger para a tabela de confronto.
- `findings[].path`, `line`, `side`: obrigatórios para achado ativo. O gate exige que a linha exista em um hunk do diff do lado indicado (`RIGHT` = lado novo, `LEFT` = lado antigo).
- `findings[].evidence`: pelo menos uma evidência para achado ativo.
- `red_team.attack` e `red_team.resolution`: obrigatórios para todos os achados.
- `preview.approved`: só pode ser `true` depois da prévia mostrada e da autorização explícita; o gate de publicação exige `preview.shown` e `preview.approved` verdadeiros e `preview.head_sha` igual ao commit atual.
- `publication.comment_ids`: deve listar exatamente os achados ativos, na ordem em que aparecem no ledger.
- `self_pr`: `true` quando o PR é do próprio usuário.

## Evidências aceitas

| `kind` | `locator` | `detail` |
| --- | --- | --- |
| `diff` | `caminho:linha[-linha]` | opcional; precisa estar em um hunk do diff |
| `local` | `caminho:linha[-linha]` | opcional; o arquivo deve existir na raiz do projeto |
| `link` | URL http(s) | opcional |
| `official-doc` | URL da página oficial | título/seção e versão ou data |
| `record` | identificador do registro | data e autor ou papel da decisão |
| `observed-data` | consulta/recurso observado | campo com recurso e janela/período, filtros e agregado, sem dado sensível |

Para `record` e `official-doc`, o `locator` sozinho não basta: o gate exige `detail` com o contexto que permite conferir a decisão ou a versão.

## Política codificada no ledger

- PR de terceiro sem achados: `action: "approve"`, `general_body: ""`, `comment_ids: []`.
- PR de terceiro com achados: `action: "approve"`, `general_body: "Mais detalhes nos comentários."`, `comment_ids` com os achados ativos.
- PR do próprio usuário sem achados: `action: "none"`, `general_body: ""`, `comment_ids: []`.
- PR do próprio usuário com achados: `action: "comment"`, `general_body: "Mais detalhes nos comentários."`, `comment_ids` com os achados ativos.

O ledger não publica nada. Ele apenas torna a publicação verificável e impede que uma prévia antiga autorize um commit novo.
