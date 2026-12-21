#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SOURCE="$REPO_DIR/skills"
CORE_SOURCE="$REPO_DIR/rules/core.md"
DESTINATION="${SKILLS_DIR:-$HOME/.claude/skills}"
CLAUDE_RULES_DIR="${CLAUDE_RULES_DIR:-$HOME/.claude/rules}"
OPENCODE_AGENTS="${OPENCODE_AGENTS:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode/AGENTS.md}"
CORE_RULE_NAME="personal-skills-core.md"
BLOCK_START='<!-- personal-skills:core:start -->'
BLOCK_END='<!-- personal-skills:core:end -->'

usage() {
  cat <<'EOF'
Uso: ./install.sh [opções] [skill ...]

Instala as skills como links simbólicos em ~/.claude/skills (ou SKILLS_DIR),
o núcleo sempre ativo como regra pessoal em ~/.claude/rules e como bloco
gerenciado em ~/.config/opencode/AGENTS.md (ou caminhos configurados).

Sem nomes de skill, instala todas. Também aceita apenas alguns nomes, por
exemplo: ./install.sh decision-cortex

Opções:
  -f, --force             Substitui links simbólicos que apontem para outro local.
                          Diretórios e arquivos reais nunca são substituídos.
  -n, --dry-run           Mostra o que seria feito sem alterar nada.
  -u, --uninstall         Remove apenas links e blocos gerenciados por este
                          repositório; não apaga skills ou arquivos reais.
      --no-core           Instala/remove somente skills, sem o núcleo sempre ativo.
      --core-only         Instala/remove somente o núcleo, sem skills.
      --no-opencode       Não instala/remove o bloco em AGENTS.md do OpenCode.
      --create-opencode-agents
                          Cria AGENTS.md ausente mesmo quando existe fallback
                          para ~/.claude/CLAUDE.md. Isso substitui o fallback no
                          OpenCode; use só depois de migrar as regras antigas.
  -h, --help              Mostra esta ajuda.

Variáveis:
  SKILLS_DIR              Destino dos links de skills (padrão: ~/.claude/skills).
  CLAUDE_RULES_DIR        Diretório de regras pessoais do Claude Code
                          (padrão: ~/.claude/rules).
  OPENCODE_AGENTS         Arquivo global de instruções do OpenCode
                          (padrão: ~/.config/opencode/AGENTS.md).
EOF
}

force=0
dry_run=0
uninstall=0
no_core=0
core_only=0
no_opencode=0
create_opencode_agents=0
requested=()

while [ "$#" -gt 0 ]; do
  case "$1" in
    -f|--force)
      force=1
      ;;
    -n|--dry-run)
      dry_run=1
      ;;
    -u|--uninstall)
      uninstall=1
      ;;
    --no-core)
      no_core=1
      ;;
    --core-only)
      core_only=1
      ;;
    --no-opencode)
      no_opencode=1
      ;;
    --create-opencode-agents)
      create_opencode_agents=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --)
      shift
      while [ "$#" -gt 0 ]; do
        requested+=("$1")
        shift
      done
      break
      ;;
    -*)
      printf 'Opção desconhecida: %s\n' "$1" >&2
      usage >&2
      exit 2
      ;;
    *)
      requested+=("$1")
      ;;
  esac
  shift
done

if [ "$no_core" -eq 1 ] && [ "$core_only" -eq 1 ]; then
  printf 'Use apenas uma opção: --no-core ou --core-only.\n' >&2
  exit 2
fi

if [ "$core_only" -eq 1 ] && [ "${#requested[@]}" -gt 0 ]; then
  printf 'Nomes de skill não podem ser combinados com --core-only.\n' >&2
  exit 2
fi

if [ "$uninstall" -eq 0 ] && [ ! -f "$CORE_SOURCE" ] && [ "$no_core" -eq 0 ]; then
  printf 'Núcleo não encontrado: %s\n' "$CORE_SOURCE" >&2
  exit 1
fi

if [ "$core_only" -eq 0 ] && [ "${#requested[@]}" -eq 0 ]; then
  for skill_dir in "$SKILLS_SOURCE"/*/; do
    [ -f "$skill_dir/SKILL.md" ] || continue
    requested+=("$(basename -- "$skill_dir")")
  done
fi

if [ "$core_only" -eq 0 ] && [ "${#requested[@]}" -eq 0 ]; then
  printf 'Nenhuma skill encontrada em %s\n' "$SKILLS_SOURCE" >&2
  exit 1
fi

for name in "${requested[@]}"; do
  if [[ ! "$name" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || [ ! -f "$SKILLS_SOURCE/$name/SKILL.md" ]; then
    printf 'Skill inválida ou inexistente: %s\n' "$name" >&2
    exit 2
  fi
done

TMP_WORK="$(mktemp -d)"
cleanup() {
  rm -rf -- "$TMP_WORK"
}
trap cleanup EXIT

changed=0
unchanged=0
conflicts=0

install_symlink() {
  local label="$1" source_path="$2" target="$3"
  if [ -L "$target" ]; then
    local current_target expected_target
    current_target="$(readlink -f -- "$target" 2>/dev/null || true)"
    expected_target="$(readlink -f -- "$source_path")"
    if [ "$current_target" = "$expected_target" ]; then
      printf 'ok       %s -> %s\n' "$label" "$target"
      unchanged=$((unchanged + 1))
    elif [ "$force" -eq 1 ]; then
      if [ "$dry_run" -eq 1 ]; then
        printf 'trocar   %s (hoje aponta para %s)\n' "$target" "${current_target:-local inválido}"
      else
        rm -- "$target"
        ln -s -- "$source_path" "$target"
        printf 'trocado  %s -> %s\n' "$label" "$target"
      fi
      changed=$((changed + 1))
    else
      printf 'conflito %s já é um link para %s (use --force para trocar)\n' "$target" "${current_target:-local inválido}" >&2
      conflicts=$((conflicts + 1))
    fi
  elif [ -e "$target" ]; then
    printf 'conflito %s já existe e não é um link simbólico; nada foi alterado\n' "$target" >&2
    conflicts=$((conflicts + 1))
  else
    if [ "$dry_run" -eq 1 ]; then
      printf 'criar    %s -> %s\n' "$target" "$source_path"
    else
      mkdir -p -- "$(dirname -- "$target")"
      ln -s -- "$source_path" "$target"
      printf 'criado   %s -> %s\n' "$label" "$target"
    fi
    changed=$((changed + 1))
  fi
}

uninstall_symlink() {
  local target="$1" source_path="$2"
  if [ -L "$target" ]; then
    local current_target expected_target
    current_target="$(readlink -f -- "$target" 2>/dev/null || true)"
    expected_target="$(readlink -f -- "$source_path" 2>/dev/null || true)"
    if [ -n "$current_target" ] && [ "$current_target" = "$expected_target" ]; then
      if [ "$dry_run" -eq 1 ]; then
        printf 'remover  %s\n' "$target"
      else
        rm -- "$target"
        printf 'removido %s\n' "$target"
      fi
      changed=$((changed + 1))
    else
      printf 'manter   %s (não aponta para este repositório)\n' "$target"
      unchanged=$((unchanged + 1))
    fi
  elif [ -e "$target" ]; then
    printf 'manter   %s (não é link simbólico)\n' "$target"
    unchanged=$((unchanged + 1))
  fi
}

render_block() {
  local output_file="$1"
  {
    printf '%s\n' "$BLOCK_START"
    cat -- "$CORE_SOURCE"
    printf '%s\n' "$BLOCK_END"
  } > "$output_file"
}

count_line() {
  local marker="$1" file="$2"
  grep -Fxc -- "$marker" "$file" 2>/dev/null || true
}

replace_block() {
  local file="$1" start_line="$2" end_line="$3" replacement="$4"
  local temp_file="$TMP_WORK/agents.new"
  {
    head -n "$((start_line - 1))" -- "$file"
    cat -- "$replacement"
    tail -n +"$((end_line + 1))" -- "$file"
  } > "$temp_file"
  cat -- "$temp_file" > "$file"
}

install_opencode_block() {
  local block_file="$TMP_WORK/core-block.md"
  render_block "$block_file"

  if [ ! -e "$OPENCODE_AGENTS" ]; then
    if [ -e "$HOME/.claude/CLAUDE.md" ] && [ "$create_opencode_agents" -eq 0 ]; then
      printf 'conflito %s não existe e o OpenCode usa ~/.claude/CLAUDE.md como fallback; migre as regras para AGENTS.md antes ou use --create-opencode-agents para criar explicitamente\n' "$OPENCODE_AGENTS" >&2
      conflicts=$((conflicts + 1))
      return
    fi
    if [ "$dry_run" -eq 1 ]; then
      printf 'criar    %s com bloco do núcleo\n' "$OPENCODE_AGENTS"
    else
      mkdir -p -- "$(dirname -- "$OPENCODE_AGENTS")"
      render_block "$OPENCODE_AGENTS"
      printf 'criado   bloco do núcleo em %s\n' "$OPENCODE_AGENTS"
    fi
    changed=$((changed + 1))
    return
  fi

  local starts ends
  starts="$(count_line "$BLOCK_START" "$OPENCODE_AGENTS")"
  ends="$(count_line "$BLOCK_END" "$OPENCODE_AGENTS")"
  if [ "$starts" -eq 0 ] && [ "$ends" -eq 0 ]; then
    if [ "$dry_run" -eq 1 ]; then
      printf 'adicionar bloco do núcleo em %s\n' "$OPENCODE_AGENTS"
    else
      mkdir -p -- "$(dirname -- "$OPENCODE_AGENTS")"
      if [ -s "$OPENCODE_AGENTS" ]; then
        printf '\n' >> "$OPENCODE_AGENTS"
      fi
      cat -- "$block_file" >> "$OPENCODE_AGENTS"
      printf 'adicionado bloco do núcleo em %s\n' "$OPENCODE_AGENTS"
    fi
    changed=$((changed + 1))
    return
  fi

  if [ "$starts" -ne 1 ] || [ "$ends" -ne 1 ]; then
    printf 'conflito marcadores do núcleo inválidos em %s; nada foi alterado\n' "$OPENCODE_AGENTS" >&2
    conflicts=$((conflicts + 1))
    return
  fi

  local start_line end_line current_block="$TMP_WORK/core-block.current"
  start_line="$(grep -Fn -- "$BLOCK_START" "$OPENCODE_AGENTS" | cut -d: -f1)"
  end_line="$(grep -Fn -- "$BLOCK_END" "$OPENCODE_AGENTS" | cut -d: -f1)"
  if [ "$start_line" -ge "$end_line" ]; then
    printf 'conflito marcadores do núcleo fora de ordem em %s; nada foi alterado\n' "$OPENCODE_AGENTS" >&2
    conflicts=$((conflicts + 1))
    return
  fi

  awk -v start="$BLOCK_START" -v end="$BLOCK_END" '
    $0 == start { inside = 1 }
    inside { print }
    $0 == end { inside = 0 }
  ' "$OPENCODE_AGENTS" > "$current_block"

  if cmp -s -- "$current_block" "$block_file"; then
    printf 'ok       bloco do núcleo em %s\n' "$OPENCODE_AGENTS"
    unchanged=$((unchanged + 1))
  elif [ "$dry_run" -eq 1 ]; then
    printf 'atualizar bloco do núcleo em %s\n' "$OPENCODE_AGENTS"
    changed=$((changed + 1))
  else
    replace_block "$OPENCODE_AGENTS" "$start_line" "$end_line" "$block_file"
    printf 'atualizado bloco do núcleo em %s\n' "$OPENCODE_AGENTS"
    changed=$((changed + 1))
  fi
}

uninstall_opencode_block() {
  if [ ! -f "$OPENCODE_AGENTS" ]; then
    return
  fi
  local starts ends
  starts="$(count_line "$BLOCK_START" "$OPENCODE_AGENTS")"
  ends="$(count_line "$BLOCK_END" "$OPENCODE_AGENTS")"
  if [ "$starts" -eq 0 ] && [ "$ends" -eq 0 ]; then
    return
  fi
  if [ "$starts" -ne 1 ] || [ "$ends" -ne 1 ]; then
    printf 'conflito marcadores do núcleo inválidos em %s; nada foi alterado\n' "$OPENCODE_AGENTS" >&2
    conflicts=$((conflicts + 1))
    return
  fi
  local start_line end_line
  start_line="$(grep -Fn -- "$BLOCK_START" "$OPENCODE_AGENTS" | cut -d: -f1)"
  end_line="$(grep -Fn -- "$BLOCK_END" "$OPENCODE_AGENTS" | cut -d: -f1)"
  if [ "$start_line" -ge "$end_line" ]; then
    printf 'conflito marcadores do núcleo fora de ordem em %s; nada foi alterado\n' "$OPENCODE_AGENTS" >&2
    conflicts=$((conflicts + 1))
    return
  fi
  if [ "$dry_run" -eq 1 ]; then
    printf 'remover  bloco do núcleo em %s\n' "$OPENCODE_AGENTS"
  else
    local temp_file="$TMP_WORK/agents.removed"
    {
      head -n "$((start_line - 1))" -- "$OPENCODE_AGENTS"
      tail -n +"$((end_line + 1))" -- "$OPENCODE_AGENTS"
    } > "$temp_file"
    cat -- "$temp_file" > "$OPENCODE_AGENTS"
    printf 'removido bloco do núcleo em %s\n' "$OPENCODE_AGENTS"
  fi
  changed=$((changed + 1))
}

if [ "$core_only" -eq 0 ]; then
  for name in "${requested[@]}"; do
    source_dir="$SKILLS_SOURCE/$name"
    target="$DESTINATION/$name"
    if [ "$uninstall" -eq 1 ]; then
      uninstall_symlink "$target" "$source_dir"
    else
      install_symlink "$source_dir" "$source_dir" "$target"
    fi
  done
fi

if [ "$no_core" -eq 0 ]; then
  rule_target="$CLAUDE_RULES_DIR/$CORE_RULE_NAME"
  if [ "$uninstall" -eq 1 ]; then
    uninstall_symlink "$rule_target" "$CORE_SOURCE"
    if [ "$no_opencode" -eq 0 ]; then
      uninstall_opencode_block
    fi
  else
    install_symlink "$CORE_SOURCE" "$CORE_SOURCE" "$rule_target"
    if [ "$no_opencode" -eq 0 ]; then
      install_opencode_block
    fi
  fi
fi

if [ "$uninstall" -eq 1 ]; then
  printf '\nResumo: %d removido(s)/alterado(s), %d já correto(s)/mantido(s), %d conflito(s).\n' \
    "$changed" "$unchanged" "$conflicts"
else
  printf '\nResumo: %d instalado(s)/alterado(s), %d já correto(s), %d conflito(s).\n' \
    "$changed" "$unchanged" "$conflicts"
fi

if [ "$conflicts" -gt 0 ]; then
  exit 1
fi
