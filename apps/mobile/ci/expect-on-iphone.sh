#!/usr/bin/env bash
# Waits until the simulated iPhone shows a text: expect-on-iphone.sh <text> <screenshot file>
# Reads the screen with tesseract, because Apple's own text recognition fails on GitHub's Macs.
set -euo pipefail
mkdir -p "$(dirname "$2")"
text=''
for _ in $(seq 60); do
  sleep 5
  xcrun simctl io booted screenshot "$2" 2>/dev/null || continue
  text=$(tesseract "$2" - --psm 11 2>/dev/null | grep . || true)
  if grep -qF "$1" <<<"$text"; then
    echo "Found: $1"
    exit
  fi
done
printf 'Never saw "%s". The screen says:\n%s\n' "$1" "$text"
exit 1
