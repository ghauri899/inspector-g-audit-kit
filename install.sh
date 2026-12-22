#!/usr/bin/env bash
# Inspector G Audit Kit - manual installer (alternative to the plugin install).
# Copies every skill to your personal skills folder so it works in EVERY project.
# Usage: ./install.sh              install or update
#        ./install.sh --uninstall  remove the skills (your learnings are kept)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
CMDS="${CLAUDE_COMMANDS_DIR:-$HOME/.claude/commands}"
LEARN="$HOME/.claude/saas-audit-learnings"
SKILLS=()
for d in "$HERE"/skills/*/; do
  [[ -f "$d/SKILL.md" ]] && SKILLS+=("$(basename "$d")")
done

if [[ "${1:-}" == "--uninstall" ]]; then
  for s in "${SKILLS[@]}"; do rm -rf "${DEST:?}/$s"; done
  rm -f "$CMDS"/ig-*.md
  echo "Removed ${#SKILLS[@]} skills from $DEST and the /ig-* commands (learnings kept in $LEARN)."
  exit 0
fi

if [[ -d "$HOME/.claude/plugins" ]] && grep -rqs '"inspector-g"' "$HOME/.claude/plugins" 2>/dev/null; then
  echo "Note: the inspector-g plugin also seems to be installed. Use one method, not both,"
  echo "or each skill will appear twice. Remove the plugin with: claude plugin uninstall inspector-g"
fi

mkdir -p "$DEST" "$LEARN"
# Backups go OUTSIDE the skills folder, so Claude never loads two copies of a skill.
BACKUP="$HOME/.claude/saas-audit-backups/$(date +%Y%m%d-%H%M%S)"
for s in "${SKILLS[@]}"; do
  if [[ -d "$DEST/$s" ]]; then
    mkdir -p "$BACKUP"
    mv "$DEST/$s" "$BACKUP/$s"
  fi
  if [[ -d "$DEST/$s.bak" ]]; then   # left behind by installer v1
    mkdir -p "$BACKUP"
    mv "$DEST/$s.bak" "$BACKUP/$s.old-bak"
  fi
  cp -R "$HERE/skills/$s" "$DEST/$s"
done
[[ -d "$BACKUP" ]] && echo "Old version saved in $BACKUP"

# Short commands: /ig-quick, /ig-ui, /ig-billing ... (the plugin install names them /inspector-g:quick etc.)
mkdir -p "$CMDS"
rm -f "$CMDS"/ig-*.md
for c in "$HERE"/commands/*.md; do cp "$c" "$CMDS/ig-$(basename "$c")"; done
find "$DEST" -path "*/scripts/*.py" -exec chmod +x {} + 2>/dev/null || true

if [[ ! -f "$LEARN/learnings.md" ]]; then
  cp "$HERE/skills/audit-retro/assets/learnings-template.md" "$LEARN/learnings.md"
fi
[[ -f "$LEARN/changelog.md" ]] || echo "# Changelog of approved skill edits" > "$LEARN/changelog.md"

echo "Installed ${#SKILLS[@]} skills into $DEST"
echo "Learnings file: $LEARN/learnings.md"
echo "Installed $(ls "$HERE"/commands/*.md | wc -l | tr -d " ") short commands into $CMDS (type /ig- to see them)"
echo "Restart Claude Code, open any project and say: audit this project   (or /ig-quick for a fast scan)"
