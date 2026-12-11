#!/usr/bin/env bash
# Blox Shorts - one-time setup for macOS / Linux.
# Needs: git, ffmpeg, uv (https://docs.astral.sh/uv/), Node.js 18+ (three.js/mixed), Blender 5.2+ (blender/mixed library).
#   bash setup.sh [all|blender|threejs|mixed] [--library DIR] [--skip-library] [--test]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
KIT="$ROOT/blox-studio"; LIB="$ROOT/asset-library"
UPSTREAM=https://github.com/BetaVersionHQ/beta-version-blox-studio
COMMIT=7142ea3a5b8daee3df8248a491de429b4decbf12
ENGINE=all; TEST=0; SKIPLIB=0
while [ $# -gt 0 ]; do case "$1" in
  --library) LIB="$2"; shift ;; --skip-library) SKIPLIB=1 ;; --test) TEST=1 ;; *) ENGINE="$1" ;; esac; shift; done
case "$ENGINE" in all) B=1; T=1; M=1 ;; blender) B=1; T=0; M=0 ;; threejs) B=0; T=1; M=0 ;; mixed) B=0; T=1; M=1 ;;
  *) echo "engine: all | blender | threejs | mixed"; exit 1 ;; esac

need() { command -v "$1" >/dev/null || { echo "missing: $1 - install it first (macOS: brew install $1)"; exit 1; }; }
need git; need ffmpeg; need uv; [ $T = 1 ] && need node
BLENDER="${BLENDER:-$(command -v blender || true)}"
[ -z "$BLENDER" ] && [ -x /Applications/Blender.app/Contents/MacOS/Blender ] && BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
if [ $B = 1 ] || { [ $M = 1 ] && [ $SKIPLIB = 0 ]; }; then
  [ -z "$BLENDER" ] && { echo "Blender not found: install Blender 5.2+ and set BLENDER=/path/to/blender"; exit 1; }
  echo "Blender: $BLENDER"
fi

if [ $B = 1 ]; then
  [ -d "$KIT" ] || git clone "$UPSTREAM" "$KIT"
  git -C "$KIT" fetch --quiet origin
  if [ -z "$(git -C "$KIT" status --porcelain --untracked-files=no)" ]; then
    git -C "$KIT" checkout --quiet "$COMMIT"; git -C "$KIT" apply --whitespace=nowarn "$ROOT/patches/blox-shorts.patch"; echo "patch applied"
  else echo "kit already patched - skipping"; fi
  cp -R "$ROOT/kit-extras/cast" "$KIT/kit/"; cp -R "$ROOT/kit-extras/projects/." "$KIT/kit/projects/"
  [ -x "$KIT/.venv/bin/python" ] || uv venv --python 3.11 "$KIT/.venv"
  uv pip install --python "$KIT/.venv/bin/python" -r "$KIT/kit/requirements.txt" -r "$KIT/kit/requirements-voice.txt"
  printf '{\n  "blender": "%s",\n  "branding": false\n}\n' "$BLENDER" > "$KIT/kit/config.json"
fi

if [ $T = 1 ]; then
  (cd "$ROOT/engines/threejs/template" && npm install --no-fund --no-audit --loglevel=error)
  [ $M = 1 ] && (cd "$ROOT/engines/mixed/template" && npm install --no-fund --no-audit --loglevel=error)
  [ -x "$ROOT/.venv-tools/bin/python" ] || uv venv --python 3.11 "$ROOT/.venv-tools"
  uv pip install --python "$ROOT/.venv-tools/bin/python" faster-whisper numpy
fi
[ $M = 1 ] && [ $SKIPLIB = 0 ] && "$ROOT/.venv-tools/bin/python" "$ROOT/assets/build_library.py" "$LIB" --blender "$BLENDER"

SKILL="$HOME/.claude/skills/blox-shorts"; mkdir -p "$SKILL/engines"
for f in SKILL.md engines/blender.md engines/threejs.md engines/mixed.md; do
  sed -e "s#{{ROOT}}#$ROOT#g" -e "s#{{KIT}}#$KIT/kit#g" -e "s#{{LIBRARY}}#$LIB#g" -e "s#/Scripts/python#/bin/python#g" "$ROOT/skill/$f" > "$SKILL/$f"
done
echo "skill installed: $SKILL"

if [ $TEST = 1 ]; then
  [ $B = 1 ] && (cd "$KIT" && .venv/bin/python kit/run.py kit/projects/test10 all)
  [ $T = 1 ] && (cd "$ROOT/engines/threejs/template" && node render.js 2)
  [ $M = 1 ] && (cd "$ROOT/engines/mixed/template" && node render.js 2)
fi
echo "Done. In Claude Code type: /blox-shorts In this town, your shadow only follows you if you told the truth today."
