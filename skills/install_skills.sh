#!/usr/bin/env bash
# Install the Claude4Blender skills so Claude Code (and Codex, which reads ~/.agents/skills) can use them.
#   ./install_skills.sh --dry-run          show what would be copied
#   ./install_skills.sh                    copy into ~/.claude/skills (skips skills that already exist)
#   ./install_skills.sh --target both --force
#   ./install_skills.sh --dest DIR         copy somewhere else (for testing)
#   ./install_skills.sh --uninstall
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
skills=(claude4blender blender-studio blender-craft hunyuan3d unirig dream-loop saas-animation)
target=claude dest="" force=0 dry=0 un=0
while [ $# -gt 0 ]; do
  case "$1" in
    --target) target="$2"; shift 2 ;; --dest) dest="$2"; shift 2 ;;
    --force) force=1; shift ;; --dry-run) dry=1; shift ;; --uninstall) un=1; shift ;;
    -h|--help) sed -n '2,7p' "$0"; exit 0 ;; *) echo "unknown arg $1"; exit 1 ;;
  esac
done
case "$target" in claude|agents|both) ;; *) echo "--target must be claude, agents or both"; exit 1 ;; esac
# Works with the bash 3.2 that ships with macOS (no empty-array expansion under set -u).
dests=()
if [ -n "$dest" ]; then dests+=("$dest"); else
  [ "$target" = claude ] || [ "$target" = both ] && dests+=("$HOME/.claude/skills")
  [ "$target" = agents ] || [ "$target" = both ] && dests+=("$HOME/.agents/skills")
fi
for d in "${dests[@]}"; do
  for s in "${skills[@]}"; do
    src="$here/$s"; dst="$d/$s"
    [ -f "$src/SKILL.md" ] || { echo "missing $src"; continue; }
    if [ $un = 1 ]; then [ -e "$dst" ] && { echo "remove $dst"; [ $dry = 1 ] || rm -rf "$dst"; }; continue; fi
    if [ -e "$dst" ] && [ $force = 0 ]; then echo "skip   $dst (exists; use --force)"; continue; fi
    echo "copy   $s -> $dst"; [ $dry = 1 ] && continue
    mkdir -p "$d"; rm -rf "$dst"; cp -R "$src" "$dst"; find "$dst" -name __pycache__ -type d -prune -exec rm -rf {} +
  done
done
[ $dry = 1 ] && echo "(dry run: nothing changed)" || true
