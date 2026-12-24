#!/usr/bin/env bash
set -euo pipefail

if [ $# -ne 1 ] || [ ! -d "$1" ]; then
  echo "usage: $0 <target-project-dir>" >&2
  exit 1
fi

src="$(cd "$(dirname "$0")" && pwd)"
dst="$(cd "$1" && pwd)"

merge_json='
import json, sys
kind, source, target = sys.argv[1:4]
src = json.load(open(source))
dst = json.load(open(target))
if kind == "settings":
    sp, dp = src.get("permissions", {}), dst.setdefault("permissions", {})
    for level in ("allow", "deny", "ask"):
        have = dp.setdefault(level, [])
        added = [r for r in sp.get(level, []) if r not in have]
        have.extend(added)
        for r in added:
            print(f"  + {level}: {r}")
    for key, value in src.items():
        if key != "permissions" and key not in dst:
            dst[key] = value
            print(f"  + {key}")
else:
    have = dst.setdefault("instructions", [])
    added = [r for r in src.get("instructions", []) if r not in have]
    have.extend(added)
    for r in added:
        print(f"  + instructions: {r}")
    print("  ! permissions are not merged: copy the permission block of the source opencode.json by hand if you want the workflow to run without prompts")
json.dump(dst, open(target, "w"), indent=2)
open(target, "a").write("\n")
'

merge() {
  kind="$1"; rel="$2"
  if ! command -v python3 >/dev/null 2>&1; then
    echo "skip   $rel (already exists; python3 is needed to merge it, add the entries of $src/$rel by hand)"
    return
  fi
  echo "merge  $rel"
  python3 -I -c "$merge_json" "$kind" "$src/$rel" "$dst/$rel" || echo "skip   $rel (not plain JSON; add the entries of $src/$rel by hand)"
}

cd "$src"
find . -type f ! -name install.sh | sort | while IFS= read -r file; do
  rel="${file#./}"
  if [ ! -e "$dst/$rel" ]; then
    mkdir -p "$dst/$(dirname "$rel")"
    cp "$file" "$dst/$rel"
    echo "copy   $rel"
    continue
  fi
  case "$rel" in
    .claude/settings.json) merge settings "$rel" ;;
    opencode.json) merge opencode "$rel" ;;
    CLAUDE.md)
      if grep -q '^@AGENTS.md[[:space:]]*$' "$dst/$rel"; then
        echo "skip   $rel (already imports AGENTS.md)"
      else
        printf '\n@AGENTS.md\n' >> "$dst/$rel"
        echo "append $rel (added the @AGENTS.md import)"
      fi
      ;;
    *) echo "skip   $rel (already exists)" ;;
  esac
done

echo
echo "Done. Next: fill in the '(fill in)' sections of $dst/AGENTS.md."
