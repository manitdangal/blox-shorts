#!/usr/bin/env bash
# Blox Shorts (Blender) - one-time setup for macOS / Linux.
# Needs: git, ffmpeg, uv (https://docs.astral.sh/uv/), Blender 5.2+. Run:  bash setup.sh   (add --test to render the test video)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
KIT="$ROOT/blox-studio"
UPSTREAM=https://github.com/BetaVersionHQ/beta-version-blox-studio
COMMIT=7142ea3a5b8daee3df8248a491de429b4decbf12

for c in git ffmpeg uv; do command -v $c >/dev/null || { echo "missing: $c - install it first (macOS: brew install $c)"; exit 1; }; done
BLENDER="${BLENDER:-$(command -v blender || true)}"
[ -z "$BLENDER" ] && [ -x /Applications/Blender.app/Contents/MacOS/Blender ] && BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
[ -z "$BLENDER" ] && { echo "Blender not found: install Blender 5.2+ and set BLENDER=/path/to/blender"; exit 1; }
echo "Blender: $BLENDER"

[ -d "$KIT" ] || git clone "$UPSTREAM" "$KIT"
git -C "$KIT" fetch --quiet origin
if [ -z "$(git -C "$KIT" status --porcelain --untracked-files=no)" ]; then
  git -C "$KIT" checkout --quiet "$COMMIT"
  git -C "$KIT" apply --whitespace=nowarn "$ROOT/patches/blox-shorts.patch"
  echo "patch applied"
else
  echo "kit already patched - skipping"
fi

cp -R "$ROOT/kit-extras/cast" "$KIT/kit/"
cp -R "$ROOT/kit-extras/projects/." "$KIT/kit/projects/"

[ -x "$KIT/.venv/bin/python" ] || uv venv --python 3.11 "$KIT/.venv"
uv pip install --python "$KIT/.venv/bin/python" -r "$KIT/kit/requirements.txt" -r "$KIT/kit/requirements-voice.txt"

printf '{\n  "blender": "%s",\n  "branding": false\n}\n' "$BLENDER" > "$KIT/kit/config.json"

SKILL="$HOME/.claude/skills/blox-shorts-blender"
mkdir -p "$SKILL"
sed "s#{{KIT}}#$KIT/kit#g" "$ROOT/skill/SKILL.md" > "$SKILL/SKILL.md"
echo "skill installed: $SKILL"

if [ "${1:-}" = "--test" ]; then
  (cd "$KIT" && .venv/bin/python kit/run.py kit/projects/test10 all)
  echo "video: $KIT/kit/projects/test10/out/test10.mp4"
fi
echo "Done. In Claude Code type: /blox-shorts-blender a short about a kid whose shadow walks home without him"
