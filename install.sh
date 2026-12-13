#!/usr/bin/env bash
set -euo pipefail

# maxel installer — wires the maxel skill + local readiness CLI into AI coding agents.
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/ArioMoniri/maxel/main/install.sh | bash
#   ./install.sh --target claude --project /path/to/repo
#   ./install.sh --target all --global

REPO_SLUG="${MAXEL_REPO:-ArioMoniri/maxel}"
BRANCH="${MAXEL_BRANCH:-main}"
TARGET="auto"
SCOPE="project"
PROJECT_DIR="."

usage() {
  cat <<'EOF'
maxel installer

Options:
  --target <name>    auto (default), claude, codex, cursor, antigravity, opencode, all
  --project <dir>    Target repository root for project-scoped install (default: .)
  --global           Install into user-global agent skill directories ($HOME)
  -h, --help         Show this help
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)      TARGET="${2:?missing value for --target}"; shift 2 ;;
    --project)     PROJECT_DIR="${2:?missing value for --project}"; shift 2 ;;
    --global)      SCOPE="global"; shift ;;
    -h|--help)     usage; exit 0 ;;
    *)             echo "Unknown option: $1" >&2; usage; exit 2 ;;
  esac
done

TMP_DIR=""
cleanup() {
  if [[ -n "$TMP_DIR" && -d "$TMP_DIR" ]]; then
    rm -rf "$TMP_DIR"
  fi
}
trap cleanup EXIT

# Locate source directory: local checkout if run inside repo, otherwise fetch tarball.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [[ -n "$SCRIPT_DIR" && -f "$SCRIPT_DIR/skills/maxel/SKILL.md" ]]; then
  SRC_ROOT="$SCRIPT_DIR"
else
  TMP_DIR="$(mktemp -d)"
  TAR_URL="https://github.com/${REPO_SLUG}/archive/refs/heads/${BRANCH}.tar.gz"
  echo "Downloading maxel from ${TAR_URL}..."
  curl -fsSL "$TAR_URL" | tar -xz -C "$TMP_DIR"
  SRC_ROOT="$(find "$TMP_DIR" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
  if [[ ! -f "${SRC_ROOT}/skills/maxel/SKILL.md" ]]; then
    echo "Error: downloaded archive did not contain skills/maxel/SKILL.md" >&2
    exit 1
  fi
fi

install_skill_dir() {
  local dest="$1"
  mkdir -p "$dest"
  cp -R "${SRC_ROOT}/skills/maxel/." "$dest/"
  chmod +x "${dest}/scripts/maxel_audit.py"
  echo "  ✓ Installed skill -> ${dest}"
}

install_cursor_rule() {
  local base="$1"
  local dest="${base}/.cursor/rules"
  mkdir -p "$dest"
  cp "${SRC_ROOT}/adapters/cursor/maxel.mdc" "${dest}/maxel.mdc"
  echo "  ✓ Installed Cursor rule -> ${dest}/maxel.mdc"
}

echo ""
echo "Installing maxel (target=${TARGET}, scope=${SCOPE})..."

if [[ "$SCOPE" == "global" ]]; then
  case "$TARGET" in
    auto)
      install_skill_dir "${HOME}/.agents/skills/maxel"
      [[ -d "${HOME}/.claude" ]] && install_skill_dir "${HOME}/.claude/skills/maxel"
      [[ -d "${HOME}/.codex" ]] && install_skill_dir "${HOME}/.codex/skills/maxel"
      [[ -d "${HOME}/.gemini/config" ]] && install_skill_dir "${HOME}/.gemini/config/skills/maxel"
      ;;
    claude)      install_skill_dir "${HOME}/.claude/skills/maxel" ;;
    codex)       install_skill_dir "${HOME}/.codex/skills/maxel" ;;
    antigravity) install_skill_dir "${HOME}/.gemini/config/skills/maxel" ;;
    opencode)    install_skill_dir "${HOME}/.agents/skills/maxel" ;;
    cursor)      install_skill_dir "${HOME}/.cursor/skills/maxel" ;;
    all)
      install_skill_dir "${HOME}/.agents/skills/maxel"
      install_skill_dir "${HOME}/.claude/skills/maxel"
      install_skill_dir "${HOME}/.codex/skills/maxel"
      install_skill_dir "${HOME}/.gemini/config/skills/maxel"
      install_skill_dir "${HOME}/.cursor/skills/maxel"
      ;;
    *) echo "Unknown target: ${TARGET}" >&2; exit 2 ;;
  esac
  AUDIT_CMD="python3 ~/.agents/skills/maxel/scripts/maxel_audit.py --repo ."
else
  BASE="$(cd "$PROJECT_DIR" && pwd)"
  case "$TARGET" in
    auto)
      install_skill_dir "${BASE}/.agents/skills/maxel"
      [[ -d "${BASE}/.claude" ]] && install_skill_dir "${BASE}/.claude/skills/maxel"
      [[ -d "${BASE}/.cursor" ]] && install_cursor_rule "${BASE}"
      ;;
    claude)      install_skill_dir "${BASE}/.claude/skills/maxel" ;;
    codex)       install_skill_dir "${BASE}/.agents/skills/maxel" ;;
    antigravity) install_skill_dir "${BASE}/.agents/skills/maxel" ;;
    opencode)    install_skill_dir "${BASE}/.agents/skills/maxel" ;;
    cursor)
      install_skill_dir "${BASE}/.agents/skills/maxel"
      install_cursor_rule "${BASE}"
      ;;
    all)
      install_skill_dir "${BASE}/.agents/skills/maxel"
      install_skill_dir "${BASE}/.claude/skills/maxel"
      install_cursor_rule "${BASE}"
      ;;
    *) echo "Unknown target: ${TARGET}" >&2; exit 2 ;;
  esac
  AUDIT_CMD="python3 .agents/skills/maxel/scripts/maxel_audit.py --repo . --scan-sessions"
fi

echo ""
echo "Done! Next steps:"
echo "  1. Check your repo's local readiness score (/50) & session scope:"
echo "     ${AUDIT_CMD}"
echo "  2. Ask your coding agent: \"Use the maxel skill to audit this repo and help me tighten our workflow before running Paxel.\""
echo ""
