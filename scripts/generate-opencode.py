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

FORBIDDEN_COMMAND_KEYS = ("agent", "context", "interactive")

SKILL_NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SKILL_REFERENCE = re.compile(r"`([a-z0-9]+(?:-[a-z0-9]+)*)` skill\b")
SKILL_DESCRIPTION_LIMIT = 1536
SKILL_LINE_LIMIT = 500

BODY_REPLACEMENTS = [
    ("Claude Code native tools", "OpenCode native tools"),
    (".claude/skills/", ".opencode/skills/"),
    ("`Agent(Explore)`", "the `explore` subagent"),
    ("Launch exactly one sub-agent with the Agent tool", "Launch exactly one subagent with the task tool"),
    ("`Explore` subagent", "`explore` subagent"),
    ("`Explore` agent", "`explore` subagent"),
    ("`Explore` for ", "`explore` for "),
    ("(use AskUserQuestion)", "(use the question tool)"),
    ("with AskUserQuestion", "with the question tool"),
    ("AskUserQuestion", "the question tool"),
    ("with the Agent tool", "with the task tool"),
    ("Agent tool", "task tool"),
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


def parse_list(value):
    return [v.strip() for v in value.strip().strip("[]").split(",") if v.strip()]


def translate_agent(path):
    fm, body = split_frontmatter(path.read_text())
    name = fm["name"]
    skills = parse_list(fm.get("skills", ""))
    plain, tasks = parse_tools(fm.get("tools", ""))

    perm = {}
    can_write = "Write" in plain or "Edit" in plain
    if can_write:
        perm["edit"] = {"*": "ask", "docs/**": "allow"}
    else:
        perm["edit"] = "deny"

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

    if tasks:
        t = {"*": "deny"}
        for task in tasks:
            t[lc(task)] = "allow"
        perm["task"] = t
    else:
        perm["task"] = "deny"

    front = ["---", f"description: {fm['description']}", "mode: subagent", "permission:"]
    front.extend(yaml_map(perm, 1))
    front.append("---")
    preamble = ""
    if skills:
        names = ", ".join(f"`{s}`" for s in skills)
        preamble = f"Before starting, load these skills with the skill tool: {names}.\n"
    return "\n".join(front) + "\n" + preamble + translate_body(body)


def validate_command(path, fm):
    errors = []
    forbidden = [key for key in FORBIDDEN_COMMAND_KEYS if key in fm]
    if forbidden:
        errors.append(
            "must not declare " + ", ".join(f"`{key}`" for key in forbidden)
            + ": a command holds the workflow and runs in the main session, because a subagent "
            "cannot ask the user questions"
        )
    if "description" not in fm:
        errors.append("must declare `description`")
    if errors:
        sys.exit(f"claude/.claude/commands/{path.name}: " + "; ".join(errors))


def validate_skill(directory, command_names):
    path = directory / "SKILL.md"
    where = f"claude/.claude/skills/{directory.name}"
    if not path.is_file():
        sys.exit(f"{where}: missing SKILL.md")
    text = path.read_text()
    fm, _ = split_frontmatter(text)
    errors = []
    if not SKILL_NAME.match(directory.name) or len(directory.name) > 64:
        errors.append("the directory name must be lowercase kebab-case, at most 64 characters")
    if fm.get("name") != directory.name:
        errors.append("`name` must equal the directory name")
    if not fm.get("description"):
        errors.append("must declare `description`")
    elif len(fm["description"]) > SKILL_DESCRIPTION_LIMIT:
        errors.append(f"`description` is longer than {SKILL_DESCRIPTION_LIMIT} characters")
    if len(text.splitlines()) > SKILL_LINE_LIMIT:
        errors.append(f"SKILL.md is longer than {SKILL_LINE_LIMIT} lines: move details into supporting files")
    if directory.name in command_names:
        errors.append("a skill must not share its name with a command, because both are invoked as /<name>")
    if errors:
        sys.exit(f"{where}: " + "; ".join(errors))


def validate_skill_references(skill_names, commands, agents, skills):
    for path in [*commands, *agents, *(s / "SKILL.md" for s in skills)]:
        text = path.read_text()
        fm, _ = split_frontmatter(text)
        referenced = set(SKILL_REFERENCE.findall(text)) | set(parse_list(fm.get("skills", "")))
        unknown = sorted(referenced - skill_names)
        if unknown:
            sys.exit(f"{path.relative_to(ROOT)}: references unknown skill(s) " + ", ".join(unknown))


def translate_skill(path):
    fm, body = split_frontmatter(path.read_text())
    front = ["---", f"name: {fm['name']}", f"description: {fm['description']}", "---"]
    return "\n".join(front) + "\n" + translate_body(body)


def copy_skill(src_dir, dst_dir):
    for f in sorted(src_dir.rglob("*")):
        if f.is_dir():
            continue
        dest = dst_dir / f.relative_to(src_dir)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if f == src_dir / "SKILL.md":
            dest.write_text(translate_skill(f))
        elif f.suffix == ".md":
            dest.write_text(translate_body(f.read_text()))
        else:
            shutil.copy2(f, dest)


def translate_command(path):
    fm, body = split_frontmatter(path.read_text())
    front = ["---", f"description: {fm['description']}", "---"]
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
    commands_dir = SRC / ".claude" / "commands"
    commands = sorted(commands_dir.glob("*.md")) if commands_dir.is_dir() else []
    agents = sorted((SRC / ".claude" / "agents").glob("*.md"))
    skills_root = SRC / ".claude" / "skills"
    skills = sorted(d for d in skills_root.iterdir() if d.is_dir()) if skills_root.is_dir() else []
    for c in commands:
        fm, _ = split_frontmatter(c.read_text())
        validate_command(c, fm)
    for s in skills:
        validate_skill(s, {c.stem for c in commands})
    validate_skill_references({s.name for s in skills}, commands, agents, skills)

    (out / ".opencode" / "agents").mkdir(parents=True)
    if commands:
        (out / ".opencode" / "commands").mkdir(parents=True)
    for a in agents:
        (out / ".opencode" / "agents" / a.name).write_text(translate_agent(a))
    for s in skills:
        copy_skill(s, out / ".opencode" / "skills" / s.name)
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
