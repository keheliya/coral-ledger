#!/bin/sh
# Maintainer-only: requires GitHub CLI authentication with repo administration access.
set -eu
gh repo edit "${1:-keheliya/coral-ledger}" \
  --description 'Offline Coral Island save tracker for Linux and Steam Deck: collections, fishing and crop planning, achievements, and quest guides.' \
  --add-topic coral-island \
  --add-topic steam-deck \
  --add-topic farming-sim \
  --add-topic cozy-games \
  --add-topic game-companion \
  --add-topic save-game \
  --add-topic progress-tracker \
  --add-topic completionist \
  --add-topic offline \
  --add-topic python \
  --add-topic linux
