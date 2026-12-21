#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SOURCE="$REPO_DIR/skills"
DESTINATION="${SKILLS_DIR:-$HOME/.claude/skills}"

usage() {
  cat <<'EOF'
Uso: ./install.sh [opções] [skill ...]

Cria links simbólicos das skills deste repositório em ~/.claude/skills
(ou em SKILLS_DIR, se definido). Esse é o diretório pessoal lido pelo
Claude Code e também descoberto pelo OpenCode.

Sem argumentos, instala todas as skills. Também é possível informar apenas
alguns nomes, por exemplo: ./install.sh decision-cortex

Opções:
  -f, --force    Substitui links simbólicos existentes que apontem para outro
                 local. Diretórios e arquivos reais nunca são substituídos.
  -n, --dry-run  Mostra o que seria feito sem alterar nada.
  -h, --help     Mostra esta ajuda.

Variáveis:
  SKILLS_DIR     Diretório de destino dos links (padrão: ~/.claude/skills).
EOF
}

force=0
dry_run=0
requested=()

while [ "$#" -gt 0 ]; do
  case "$1" in
    -f|--force)
      force=1
      ;;
    -n|--dry-run)
      dry_run=1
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

if [ "${#requested[@]}" -eq 0 ]; then
  for skill_dir in "$SKILLS_SOURCE"/*/; do
    [ -f "$skill_dir/SKILL.md" ] || continue
    requested+=("$(basename -- "$skill_dir")")
  done
fi

if [ "${#requested[@]}" -eq 0 ]; then
  printf 'Nenhuma skill encontrada em %s\n' "$SKILLS_SOURCE" >&2
  exit 1
fi

for name in "${requested[@]}"; do
  if [[ ! "$name" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || [ ! -f "$SKILLS_SOURCE/$name/SKILL.md" ]; then
    printf 'Skill inválida ou inexistente: %s\n' "$name" >&2
    exit 2
  fi
done

if [ "$dry_run" -eq 0 ]; then
  mkdir -p -- "$DESTINATION"
fi

installed=0
unchanged=0
conflicts=0

for name in "${requested[@]}"; do
  source_dir="$SKILLS_SOURCE/$name"
  target="$DESTINATION/$name"

  if [ -L "$target" ]; then
    current_target="$(readlink -f -- "$target" 2>/dev/null || true)"
    expected_target="$(readlink -f -- "$source_dir")"
    if [ "$current_target" = "$expected_target" ]; then
      printf 'ok       %s -> %s\n' "$target" "$source_dir"
      unchanged=$((unchanged + 1))
    elif [ "$force" -eq 1 ]; then
      if [ "$dry_run" -eq 1 ]; then
        printf 'trocar   %s (hoje aponta para %s)\n' "$target" "${current_target:-local inválido}"
      else
        rm -- "$target"
        ln -s -- "$source_dir" "$target"
        printf 'trocado  %s -> %s\n' "$target" "$source_dir"
      fi
      installed=$((installed + 1))
    else
      printf 'conflito %s já é um link para %s (use --force para trocar)\n' "$target" "${current_target:-local inválido}" >&2
      conflicts=$((conflicts + 1))
    fi
  elif [ -e "$target" ]; then
    printf 'conflito %s já existe e não é um link simbólico; nada foi alterado\n' "$target" >&2
    conflicts=$((conflicts + 1))
  else
    if [ "$dry_run" -eq 1 ]; then
      printf 'criar    %s -> %s\n' "$target" "$source_dir"
    else
      ln -s -- "$source_dir" "$target"
      printf 'criado   %s -> %s\n' "$target" "$source_dir"
    fi
    installed=$((installed + 1))
  fi
done

printf '\nResumo: %d instalada(s)/alterada(s), %d já correta(s), %d conflito(s).\n' \
  "$installed" "$unchanged" "$conflicts"

if [ "$conflicts" -gt 0 ]; then
  exit 1
fi
