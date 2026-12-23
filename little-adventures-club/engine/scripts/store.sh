#!/bin/bash
# renders every Payhip store image: scripts/store.sh [name...]
cd "$(dirname "$0")/.."; O=../loja/imagens; mkdir -p $O out
npx remotion bundle --out-dir out/bundle >/dev/null
[ $# -gt 0 ] || set -- $(grep -o 'id="store-[^"]*' src/Root.tsx | sed 's/id="store-//')
printf '%s\n' "$@" | xargs -P3 -I{} npx remotion still out/bundle store-{} $O/{}.png --log=error
