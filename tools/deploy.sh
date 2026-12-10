#!/usr/bin/env bash
set -euo pipefail

card_magician="${1:?Usage: tools/deploy.sh <card-magician checkout>}"
repo="$(cd "$(dirname "$0")/.." && pwd)"
target="$card_magician/extensions/cardskins/magic/voyager-silver"

mkdir -p "$target"
rsync -a --delete "$repo/cardskin/" "$target/"
echo "Copied cardskin to $target"
