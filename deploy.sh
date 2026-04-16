#!/bin/bash
# deploy.sh — Build and deploy your Quartz site to GitHub Pages.
#
# Run this any time you want to publish updates:
#   bash deploy.sh
#
# What it does:
#   1. Preprocesses your Obsidian vault (fixes frontmatter for Quartz)
#   2. Builds the static site into the public/ folder
#   3. Pushes public/ to the gh-pages branch on GitHub
#   4. GitHub Pages serves the site from that branch automatically

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# --- Step 1: Build ---
echo "Building site..."
bash "$SCRIPT_DIR/build.sh"

# --- Step 2: Deploy to gh-pages branch ---
echo "Deploying to GitHub Pages..."
cd "$SCRIPT_DIR/public"

git init -b gh-pages
git add -A
git commit -m "Deploy: $(date '+%Y-%m-%d %H:%M')"
git push -f origin gh-pages

# Clean up temporary git repo inside public/
rm -rf "$SCRIPT_DIR/public/.git"

echo ""
echo "Done! Your site will be live at https://olanharrington-tech.github.io in a minute or two."
echo "(First deploy may take up to 10 minutes for GitHub to activate Pages.)"
