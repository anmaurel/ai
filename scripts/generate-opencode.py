#!/usr/bin/env python3
"""Generate the OpenCode configuration in opencode/ from the Claude Code source in claude/.

claude/ is the single source of truth. Never edit opencode/ by hand.

Usage:
    scripts/generate-opencode.py           regenerate opencode/
    scripts/generate-opencode.py --check   exit 1 if opencode/ is out of date
"""

import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "claude"
DST = ROOT / "opencode"

SKIP_COPY = {"CLAUDE.md", "settings.json"}

NO_TOOLS_AGENTS = {
    "spec-writer": {
        "edit": {"*": "deny", "docs/specs/**": "allow"},
        "tasks": [
            "Explore", "spec-slicer", "product-reviewer", "architecture-reviewer",
            "migration-planner", "api-contract-reviewer", "security-reviewer",
            "accessibility-reviewer", "design-reviewer", "performance-reviewer",
            "dependency-reviewer", "docs-reviewer", "test-strategist",
        ],
    },
    "api-contract-proposer": {
        "edit": {"*": "deny", "docs/wiki/**": "allow"},
        "tasks": ["Explore"],
    },
}

EDIT_SCOPES = {
    "wiki-ingester": {"*": "deny", "docs/wiki/**": "allow"},
    "tech-researcher": {"*": "deny", "docs/wiki/**": "allow"},
    "project-starter": {
        "*": "deny", "docs/**": "allow", "README.md": "allow",
        "AGENTS.md": "allow", "DESIGN.md": "allow",
    },
}

BODY_REPLACEMENTS = [
    ("Claude Code native tools", "OpenCode native tools"),
    ("`Agent(Explore)`", "the `explore` subagent"),
    ("Launch exactly one sub-agent with the Agent tool", "Launch exactly one subagent with the task tool"),
    ("`Explore` subagent", "`explore` subagent"),
    ("`Explore` agent", "`explore` subagent"),
    ("`Explore` for ", "`explore` for "),
    ("(use AskUserQuestion)", "(use the question tool)"),
    ("`Grep`/`Glob`/`Read`", "`grep`/`glob`/`read`"),
    ("`Grep`/`Read`", "`grep`/`read`"),
]


def split_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError("missing frontmatter")
    fm = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        fm[k.strip()] = v.strip().strip('"')
    return fm, m.group(2)


def split_top_level(s):
    parts, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def parse_tools(tools):
    plain, tasks = set(), []
    for item in split_top_level(tools):
        m = re.match(r"^Agent\((.*)\)$", item)
        if m:
            tasks = [t.strip() for t in m.group(1).split(",") if t.strip()]
        else:
            plain.add(item)
    return plain, tasks


def yaml_map(d, indent=0):
    pad = "  " * indent
    out = []
    for k, v in d.items():
        key = f'"{k}"' if re.search(r"[^A-Za-z0-9_]", k) else k
        if isinstance(v, dict):
            out.append(f"{pad}{key}:")
            out.extend(yaml_map(v, indent + 1))
        else:
            out.append(f"{pad}{key}: {v}")
    return out


def translate_body(body):
    for old, new in BODY_REPLACEMENTS:
        body = body.replace(old, new)
    return body


def lc(name):
    return name.lower()


def translate_agent(path, command_targets):
    fm, body = split_frontmatter(path.read_text())
    name = fm["name"]
    override = NO_TOOLS_AGENTS.get(name)
    if override:
        plain = {"Read", "Bash", "WebFetch", "Write", "Edit"}
        tasks = override["tasks"]
    else:
        plain, tasks = parse_tools(fm.get("tools", ""))

    perm = {}
    can_write = "Write" in plain or "Edit" in plain
    if override:
        perm["edit"] = override["edit"]
    elif not can_write:
        perm["edit"] = "deny"
    elif name in EDIT_SCOPES:
        perm["edit"] = EDIT_SCOPES[name]
    else:
        perm["edit"] = {"*": "ask", "docs/**": "allow"}

    if "Bash" in plain:
        perm["bash"] = {
            "*": "ask",
            "git status*": "allow",
            "git diff*": "allow",
            "git log*": "allow",
            "git show*": "allow",
        }
    else:
        perm["bash"] = "deny"

    if "WebFetch" in plain:
        perm["webfetch"] = "ask"
    if "WebSearch" in plain:
        perm["websearch"] = "ask"
    if name == "keyboard-nav-auditor":
        perm["external_directory"] = "ask"

    has_command = name in command_targets
    if has_command or can_write:
        perm["question"] = "allow"

    if tasks:
        t = {"*": "deny"}
        for task in tasks:
            t[lc(task)] = "allow"
        perm["task"] = t
    else:
        perm["task"] = "deny"

    mode = "all" if has_command else "subagent"
    front = ["---", f"description: {fm['description']}", f"mode: {mode}", "permission:"]
    front.extend(yaml_map(perm, 1))
    front.append("---")
    return "\n".join(front) + "\n" + translate_body(body)


def translate_command(path):
    fm, body = split_frontmatter(path.read_text())
    front = ["---", f"description: {fm['description']}"]
    if "agent" in fm:
        front.append(f"agent: {fm['agent']}")
        front.append("subagent: false")
    front.append("---")
    return "\n".join(front) + "\n" + translate_body(body)


def build_permissions(settings):
    bash = {"*": "ask"}
    edit = {"*": "ask"}
    read = {"*": "allow"}
    webfetch = "allow"
    rules = settings["permissions"]

    def bash_pattern(rule):
        inner = rule[len("Bash("):-1]
        return inner.replace(":*", "*")

    for level in ("allow", "ask", "deny"):
        for rule in rules.get(level, []):
            if rule.startswith("Bash("):
                bash[bash_pattern(rule)] = level
            elif rule.startswith("Edit("):
                edit[rule[len("Edit("):-1]] = level
            elif rule.startswith("Read("):
                pat = rule[len("Read("):-1]
                read[pat.replace(".env*", "*.env")] = level
                if ".env*" in pat:
                    read["*.env.*"] = level
                    read["*.env.example"] = "allow"
            elif rule == "WebFetch":
                webfetch = level
    return {"$schema": "https://opencode.ai/config.json", "permission": {
        "bash": bash, "edit": edit, "read": read, "webfetch": webfetch,
    }}


def generate(out):
    commands = sorted((SRC / ".claude" / "commands").glob("*.md"))
    targets = set()
    for c in commands:
        fm, _ = split_frontmatter(c.read_text())
        if "agent" in fm:
            targets.add(fm["agent"])

    (out / ".opencode" / "agents").mkdir(parents=True)
    (out / ".opencode" / "commands").mkdir(parents=True)
    for a in sorted((SRC / ".claude" / "agents").glob("*.md")):
        (out / ".opencode" / "agents" / a.name).write_text(translate_agent(a, targets))
    for c in commands:
        (out / ".opencode" / "commands" / c.name).write_text(translate_command(c))

    settings = json.loads((SRC / ".claude" / "settings.json").read_text())
    (out / "opencode.json").write_text(json.dumps(build_permissions(settings), indent=2) + "\n")

    for f in sorted(SRC.rglob("*")):
        rel = f.relative_to(SRC)
        if f.is_dir() or rel.parts[0] == ".claude" or rel.name in SKIP_COPY:
            continue
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dest)


def tree_snapshot(base):
    return {
        str(p.relative_to(base)): p.read_bytes()
        for p in sorted(base.rglob("*")) if p.is_file()
    }


def main():
    check = "--check" in sys.argv[1:]
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "opencode"
        out.mkdir()
        generate(out)
        if check:
            if not DST.exists() or tree_snapshot(out) != tree_snapshot(DST):
                print("opencode/ is out of date: run scripts/generate-opencode.py", file=sys.stderr)
                sys.exit(1)
            print("opencode/ is up to date")
            return
        if DST.exists():
            shutil.rmtree(DST)
        shutil.copytree(out, DST)
    print(f"generated {DST.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
