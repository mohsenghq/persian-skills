#!/usr/bin/env bash
# Export .drawio -> png/svg/pdf using the local draw.io desktop build (headless via xvfb).
# Usage: export.sh <in.drawio> [out.(png|svg|pdf)] [scale]
#   default out = same name .png, scale 2
# SVG gets embedded fonts so Persian renders on machines that lack Vazirmatn.
set -euo pipefail

IN="${1:?usage: export.sh <in.drawio> [out] [scale]}"
OUT="${2:-${IN%.drawio}.png}"
SCALE="${3:-2}"
if [ -z "${DRAWIO_BIN:-}" ]; then
  for cand in "$HOME/.local/opt/drawio/opt/drawio/drawio" /usr/bin/drawio /opt/drawio/drawio; do
    [ -x "$cand" ] && DRAWIO_BIN="$cand" && break
  done
fi
DRAWIO="${DRAWIO_BIN:-}"
FMT="${OUT##*.}"

[ -n "$DRAWIO" ] && [ -x "$DRAWIO" ] || { echo "draw.io binary not found (set DRAWIO_BIN)" >&2; exit 1; }

extra=()
[ "$FMT" = svg ] && extra+=(--embed-svg-fonts)

xvfb-run -a "$DRAWIO" --no-sandbox --export --format "$FMT" --scale "$SCALE" \
  "${extra[@]}" --output "$OUT" "$IN"
ls -l "$OUT"
