#!/bin/bash
# City Reels installer for macOS / Linux. Paste in Terminal:
#   curl -fsSL https://raw.githubusercontent.com/miguelxmarin/city-reels/main/install.sh | bash
# Installs Claude Code if missing, downloads City Reels (no Git needed), installs the plugin, starts setup.
# Safe to run again: that is also how you update.
set -euo pipefail
ROOT="$HOME/CityReels"; KIT="$ROOT/kit"
printf '\n\033[33mCity Reels installer\033[0m\n'

# 1. Claude Code
CLAUDE="$(command -v claude || true)"
if [ -z "$CLAUDE" ]; then
  CLAUDE="$HOME/.local/bin/claude"
  if [ ! -x "$CLAUDE" ]; then
    echo "Installing Claude Code..."
    curl -fsSL https://claude.ai/install.sh | bash
  fi
fi
[ -x "$CLAUDE" ] || { echo "Claude Code did not install. Check your internet connection and run this line again."; exit 1; }

# 2. Download the kit (zip, so Git is not needed)
echo "Downloading City Reels..."
TMP="$(mktemp -d)"
curl -fsSL -o "$TMP/kit.zip" https://github.com/miguelxmarin/city-reels/archive/refs/heads/main.zip
if command -v unzip >/dev/null; then unzip -q "$TMP/kit.zip" -d "$TMP"; else ditto -x -k "$TMP/kit.zip" "$TMP"; fi
mkdir -p "$ROOT"; rm -rf "$KIT"; mv "$TMP/city-reels-main" "$KIT"; rm -rf "$TMP"

# 3. Install or update the plugin
echo "Installing the City Reels plugin..."
"$CLAUDE" plugin marketplace add "$KIT" >/dev/null 2>&1 || true
"$CLAUDE" plugin marketplace update city-reels >/dev/null 2>&1 || true
"$CLAUDE" plugin install city-reels@city-reels >/dev/null 2>&1 || true
"$CLAUDE" plugin update city-reels@city-reels >/dev/null 2>&1 || true
"$CLAUDE" plugin list 2>&1 | grep -q city-reels || { echo "The City Reels plugin did not install. Run this line again."; exit 1; }

# 4. Start setup (reads the keyboard, not the pipe this script came from)
printf '\n\033[32mInstalled. Claude is starting: log in if it asks, then it walks you through the rest.\033[0m\n'
cd "$ROOT"
if [ -z "${CITYREELS_NO_LAUNCH:-}" ]; then exec "$CLAUDE" "/city-reels:setup" < /dev/tty; fi
