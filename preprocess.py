#!/usr/bin/env python3
"""
preprocess.py — Obsidian-to-Quartz frontmatter fixer.

Copies the Obsidian vault to a temporary directory and fixes YAML
frontmatter issues that would cause Quartz to fail, without touching
the original vault files.

Currently fixes:
  - Unquoted Obsidian wiki links ([[...]]) in frontmatter fields
    (e.g. 'related: [[page1]], [[page2]]' → 'related: "[[page1]], [[page2]]"')

Usage:
  python3 preprocess.py <source_vault_path> <destination_path>
"""

import os
import re
import shutil
import sys


def fix_frontmatter(content: str) -> str:
    """Fix known YAML frontmatter incompatibilities in a markdown file."""
    if not content.startswith("---"):
        return content

    # Find the closing --- of the frontmatter block
    end_idx = content.find("---", 3)
    if end_idx == -1:
        return content

    frontmatter = content[3:end_idx]
    body = content[end_idx + 3:]

    # Fix any field whose value contains unquoted wiki links [[...]]
    # Matches lines like:   related: [[foo]], [[bar]]
    # Leaves already-quoted values untouched.
    def quote_wiki_links(match):
        key = match.group(1)
        value = match.group(2)
        if value.startswith('"') or value.startswith("'"):
            return match.group(0)  # already quoted, leave it
        return f'{key}"{value}"'

    frontmatter = re.sub(
        r'^(\s*[\w][\w-]*:\s*)(\[\[.+\].*)$',
        quote_wiki_links,
        frontmatter,
        flags=re.MULTILINE,
    )

    return f"---{frontmatter}---{body}"


def process_vault(source_dir: str, dest_dir: str) -> None:
    """Copy vault to dest_dir and fix frontmatter in all markdown files."""
    print(f"Copying vault from: {source_dir}")
    print(f"            to:     {dest_dir}")

    if os.path.exists(dest_dir):
        shutil.rmtree(dest_dir)

    shutil.copytree(source_dir, dest_dir)

    fixed_count = 0
    error_count = 0
    total_count = 0

    for root, dirs, files in os.walk(dest_dir):
        # Skip hidden directories (e.g. .obsidian)
        dirs[:] = [d for d in dirs if not d.startswith(".")]

        for filename in files:
            if not filename.endswith(".md"):
                continue

            total_count += 1
            filepath = os.path.join(root, filename)

            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    original = f.read()

                fixed = fix_frontmatter(original)

                if fixed != original:
                    with open(filepath, "w", encoding="utf-8") as f:
                        f.write(fixed)
                    fixed_count += 1

            except Exception as e:
                print(f"  ERROR processing {filepath}: {e}", file=sys.stderr)
                error_count += 1

    print(
        f"Done. {total_count} files scanned, "
        f"{fixed_count} fixed, "
        f"{error_count} errors."
    )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 preprocess.py <source_vault> <dest_dir>")
        sys.exit(1)

    source = sys.argv[1]
    dest = sys.argv[2]

    if not os.path.isdir(source):
        print(f"Error: source directory not found: {source}")
        sys.exit(1)

    process_vault(source, dest)
