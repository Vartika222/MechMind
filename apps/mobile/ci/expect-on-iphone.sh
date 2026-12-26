#!/usr/bin/env bash
# Waits until the simulated iPhone shows a text: expect-on-iphone.sh <text> <screenshot file>
set -euo pipefail
here=$(dirname "$0")
mkdir -p "$(dirname "$2")"
swiftc "$here/screen-text.swift" -o /tmp/screen-text
for _ in $(seq 60); do
  sleep 5
  xcrun simctl io booted screenshot "$2" 2>/dev/null || continue
  text=$(/tmp/screen-text "$2")
  if grep -qF "$1" <<<"$text"; then
    echo "Found: $1"
    exit
  fi
done
printf 'Never saw "%s". The screen says:\n%s\n' "$1" "$text"
exit 1
