#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOCK="$ROOT/external-repos.lock.json"
PRODUCTS_DIR="${PRODUCTS_DIR:-$(cd "$ROOT/../.." && pwd)/.vendor}"

if [[ ! -f "$LOCK" ]]; then
  echo "Missing lock file: $LOCK" >&2
  exit 1
fi
if ! command -v jq >/dev/null 2>&1; then
  echo "jq is required to read $LOCK" >&2
  exit 1
fi

mkdir -p "$PRODUCTS_DIR"

clone_pin() {
  local name="$1" url="$2" commit="$3"
  local dir="$PRODUCTS_DIR/$name"
  if [[ -d "$dir/.git" ]]; then
    git -C "$dir" fetch origin --depth 1 2>/dev/null || git -C "$dir" fetch origin
    git -C "$dir" checkout "$commit" 2>/dev/null || git -C "$dir" reset --hard "$commit"
  else
    git clone "$url" "$dir"
    git -C "$dir" checkout "$commit"
  fi
  echo "OK $name @ $commit -> $dir"
}

while IFS=$'\t' read -r name url commit; do
  [[ -z "$name" ]] && continue
  clone_pin "$name" "$url" "$commit"
done < <(jq -r '.repos[] | [.name,.url,.commit] | @tsv' "$LOCK")

echo ""
echo "Clones live under: $PRODUCTS_DIR"
echo "CVG capture defaults to docs/workflows/vendor/svg-capture (no full design-os-svg-animation required for export_sample_60fps)."
echo "For Quạt Giấy tokens only, use yoga-yensac-brand (see alternatives in $LOCK)."