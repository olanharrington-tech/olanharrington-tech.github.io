#!/bin/bash
# build.sh — Quartz build script with Obsidian frontmatter preprocessing.
#
# Instead of building directly from your Obsidian vault (which uses syntax
# that Quartz's YAML parser can't handle), this script:
#   1. Copies your vault to a temporary processed folder
#   2. Fixes any frontmatter incompatibilities in the copy
#   3. Builds Quartz from the processed copy
#   4. Restores the content symlink back to your vault when done
#
# Usage:
#   bash build.sh              # standard build
#   bash build.sh --serve      # build and serve locally

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VAULT_PATH="/Users/olanharrington/Documents/Obsidian/UK Government Strategy Documents/UK Government Strategy Vault"
PROCESSED_DIR="$SCRIPT_DIR/.content-processed"
CONTENT_LINK="$SCRIPT_DIR/content"

# --- Step 1: Preprocess vault content ---
echo "Preprocessing vault content..."
python3 "$SCRIPT_DIR/preprocess.py" "$VAULT_PATH" "$PROCESSED_DIR"

# --- Step 2: Point content at processed copy ---
rm -f "$CONTENT_LINK"
ln -s "$PROCESSED_DIR" "$CONTENT_LINK"

# --- Step 3: Build ---
echo "Building Quartz site..."
cd "$SCRIPT_DIR"
npx quartz build "$@"

# --- Step 4: Restore symlink to original vault ---
rm -f "$CONTENT_LINK"
ln -s "$VAULT_PATH" "$CONTENT_LINK"

echo "Build complete. Output is in: $SCRIPT_DIR/public/"
