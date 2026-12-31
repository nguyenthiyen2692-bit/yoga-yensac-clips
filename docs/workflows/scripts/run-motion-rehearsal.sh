#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT="$ROOT/motion-rehearsal.mjs"
if [[ ! -f "$SCRIPT" ]]; then
  SKILLS_ROOT="${JANG_SKILLS:-${GEMINI_SKILLS:-$HOME/.gemini/config/skills}}"
  SCRIPT="$SKILLS_ROOT/es-motion-rehearsal/scripts/motion-rehearsal.mjs"
fi

if [[ ! -f "$SCRIPT" ]]; then
  cat >&2 <<EOF
motion-rehearsal: upstream script not installed.
Clone jang-skills (private) into skills sync path, or set JANG_SKILLS to checkout root:
  skills/es-motion-rehearsal/scripts/motion-rehearsal.mjs
Public motion engine lives in design-os-svg-animation (install separately).
CVG export uses docs/workflows/scripts/export_sample_60fps.mjs + DESIGN_OS_SVG_ANIMATION checkout.
EOF
  exit 1
fi

exec node "$SCRIPT" "$@"