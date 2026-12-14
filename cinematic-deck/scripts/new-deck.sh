#!/bin/sh
# Create a new deck project from the template. Usage: new-deck.sh <target-dir>
set -e
[ -n "$1" ] || { echo "usage: new-deck.sh <target-dir>"; exit 1; }
SK="$(cd "$(dirname "$0")/.." && pwd)"
[ -e "$1/src/deck.js" ] && { echo "$1/src/deck.js already exists, not overwriting"; exit 1; }
mkdir -p "$1"
cp -r "$SK/template/src" "$SK/template/vendor" "$1/"
echo "created $1 (src, vendor). Edit $1/src/deck.js, then:"
echo "  node $SK/scripts/check.js $1"
echo "  python3 $SK/scripts/build.py $1"
