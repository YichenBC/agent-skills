#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="${SKILLS_TARGET_DIR:-$HOME/.gemini/config/skills}"
WITH_EXTERNAL=false

for arg in "$@"; do
  case "$arg" in
    --with-external) WITH_EXTERNAL=true ;;
    --target=*) TARGET_DIR="${arg#*=}" ;;
    -h|--help)
      echo "Usage: $0 [--target=<dir>] [--with-external]"
      echo "  --target=<dir>   Directory to symlink self-authored skills into (default: ~/.gemini/config/skills)"
      echo "  --with-external  Also install favorite external skills listed in external-skills.json via npx skills"
      exit 0
      ;;
    *) echo "Unknown arg: $arg" >&2; exit 1 ;;
  esac
done

mkdir -p "$TARGET_DIR"

echo "==> Linking self-authored skills from $REPO_ROOT/skills -> $TARGET_DIR"
for skill_dir in "$REPO_ROOT"/skills/*; do
  [ -d "$skill_dir" ] || continue
  name="$(basename "$skill_dir")"
  dst="$TARGET_DIR/$name"
  if [ -L "$dst" ]; then
    ln -sfn "$skill_dir" "$dst"
    echo "  [updated symlink] $name -> $skill_dir"
  elif [ -e "$dst" ]; then
    echo "  [skip] $dst exists and is not a symlink (move/remove it first to link)"
  else
    ln -s "$skill_dir" "$dst"
    echo "  [linked] $name -> $skill_dir"
  fi
done

if [ "$WITH_EXTERNAL" = true ]; then
  echo "==> Installing favorite external skills from external-skills.json"
  python3 - "$REPO_ROOT/external-skills.json" <<'PY'
import json, subprocess, sys
data = json.load(open(sys.argv[1]))
for item in data.get("favorites", []):
    cmd = item.get("install")
    if not cmd:
        continue
    print(f"  -> {item['name']}: {cmd}")
    subprocess.run(cmd, shell=True, check=False)
PY
fi

echo "Done."
