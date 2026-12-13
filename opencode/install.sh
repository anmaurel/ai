#!/usr/bin/env bash
set -euo pipefail

if [ $# -ne 1 ] || [ ! -d "$1" ]; then
  echo "usage: $0 <target-project-dir>" >&2
  exit 1
fi

src="$(cd "$(dirname "$0")" && pwd)"
dst="$(cd "$1" && pwd)"

cd "$src"
find . -type f ! -name install.sh | sort | while IFS= read -r file; do
  rel="${file#./}"
  if [ -e "$dst/$rel" ]; then
    echo "skip   $rel (already exists)"
  else
    mkdir -p "$dst/$(dirname "$rel")"
    cp "$file" "$dst/$rel"
    echo "copy   $rel"
  fi
done

echo
echo "Done. Next: fill in the '(fill in)' sections of $dst/AGENTS.md."
