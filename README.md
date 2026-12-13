# ai

Reusable AI-assistant configuration, kept stack-agnostic so it can be dropped into any project.

| Folder                       | Content                                                                              |
| ---------------------------- | ------------------------------------------------------------------------------------ |
| `claude/`                    | [Claude Code](https://claude.com/claude-code) project configuration — **source of truth** |
| `opencode/`                  | [OpenCode](https://opencode.ai) clone, **generated** from `claude/` — never edit by hand |
| `AGENTS.md` / `CLAUDE.md`      | Rules for agents working on this repo (regenerate `opencode/` after every change to `claude/`) |
| `scripts/generate-opencode.py` | Generator for `opencode/` (`--check` verifies it is up to date)                    |

## Claude Code

`claude/` mirrors the root of a project:

```
claude/
├── CLAUDE.md                  # imports AGENTS.md
├── AGENTS.md                  # project instructions skeleton — fill in per project
├── install.sh                 # copies everything into a target project (never overwrites)
├── .claude/
│   ├── settings.json          # generic permissions (read-only git, deny destructive commands and pushes; commits allowed without AI attribution)
│   ├── commands/              # slash commands
│   └── agents/                # sub-agents
└── docs/
    ├── specs/_template.md     # spec template
    └── wiki/                  # knowledge base skeleton (index + note templates)
```

### Install

```bash
./claude/install.sh /path/to/your/project
```

Existing files are skipped, never overwritten. Then fill in the `(fill in)` sections of the project's `AGENTS.md` (stack, commands, conventions, testing, CI) — every agent reads it to adapt to the project.

### Commands

| Command            | Agent                  | Purpose                                                              |
| ------------------ | ---------------------- | -------------------------------------------------------------------- |
| `/wiki`            | `wiki-ingester`        | Ingest a source (URL, file, pasted text) into `docs/wiki/`           |
| `/autoresearch`    | `tech-researcher`      | Web research on a technical topic, written into the wiki             |
| `/start-project`   | `project-starter`      | Rough requirements → wiki + spec pack + `AGENTS.md` / `DESIGN.md`    |
| `/spec`            | `spec-writer`          | Description or ticket → implementation-ready spec                    |
| `/implement-spec`  | `spec-implementer`     | Spec → TDD implementation, scoped verification, review               |
| `/contract`        | `api-contract-proposer`| Client/backend API contract proposal grounded in both codebases      |
| `/bug`             | `bug-fixer`            | Root-cause analysis, minimal fix, tests, review                      |
| `/review-diff`     | `diff-reviewer`        | Review of the current diff with a minimal set of specialist reviewers|
| `/verify`          | —                      | Scoped lint/format/test checks on changed files only                 |
| `/a11y [--fix]`    | `a11y-auditor` / `a11y-fixer` | Accessibility audit (WCAG 2.2 AA, or the project's regulatory reference); `--fix` also fixes, tests and reviews |
| `/keyboard-nav`    | `keyboard-nav-auditor` | Runtime keyboard-navigation audit with Playwright + axe-core         |
| `/critique`        | `design-critic`        | UI/UX critique grounded in `PRODUCT.md` / `DESIGN.md`                |
| `/design-init`     | —                      | Create or update `PRODUCT.md` and `DESIGN.md`                        |

The reviewers (`product`, `architecture`, `api-contract`, `security`, `accessibility`, `design`, `performance`, `dependency`, `docs`, `code`), `spec-slicer`, `test-strategist`, `migration-planner`, `diff-preparer` and `tdd-implementer` are helper agents used by the orchestrating agents above.

UI-related commands only apply to projects with a user interface.

### Design choices

- **No stack assumptions.** Tooling commands come from the "Development commands" section of `AGENTS.md`; agents never hardcode a package manager, framework or linter.
- **Scoped verification.** Agents verify changed files only and never run full suites, linters or type-checks; CI covers the full run.
- **Commits allowed, Conventional Commits, no AI attribution.** `git add`/`git commit` are allowed; `AGENTS.md` requires [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) messages and forbids any mention of Claude or another model. `settings.json` also sets `attribution` to empty strings so Claude Code appends no `Co-Authored-By` trailer to commits nor "Generated with" line to PR descriptions. `git push` and `git reset --hard` stay denied; remove those entries if you prefer otherwise.
- **Optional MCP integrations.** `spec-writer` and `api-contract-proposer` deliberately omit the `tools:` frontmatter so they inherit every tool of the session, including an issue-tracker MCP server (Jira, Linear, GitHub Issues…) if you configure one. Likewise, a code-intelligence MCP server is used when present; add the tool names to the other agents' `tools:` lists if you want them to use it.
- **Hooks and stack permissions are not included.** Auto-format hooks and permissions such as `Bash(npm run:*)` are stack-specific: add them in the project's `.claude/settings.json` or `.claude/settings.local.json`.

## OpenCode

`opencode/` is the same configuration translated for OpenCode. It is generated: edit `claude/`, then run

```bash
python3 scripts/generate-opencode.py          # regenerate opencode/
python3 scripts/generate-opencode.py --check  # exit 1 if opencode/ is stale (usable in CI)
```

Install it the same way (existing files are skipped):

```bash
./opencode/install.sh /path/to/your/project
```

It installs `.opencode/agents/`, `.opencode/commands/`, `opencode.json`, `AGENTS.md` and the `docs/` skeleton (OpenCode reads `AGENTS.md` natively, so `CLAUDE.md` is not copied).

### Translation rules

| Claude Code                               | OpenCode                                                                                         |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------ |
| `name:` frontmatter                       | dropped (the file name is the agent id)                                                          |
| `tools:` list                             | `permission:` — `edit` deny if the agent has no `Write`/`Edit`, `bash` ask + read-only git allowed, `webfetch`/`websearch` ask |
| `Agent(a, b)` in `tools:`                 | `permission.task` allow-list (`"*": deny` + one entry per agent); `task: deny` for leaf agents   |
| agent targeted by a command               | `mode: all`; helper agents are `mode: subagent`                                                  |
| command `context: fork`                   | `subagent: false` (the agent runs in the current session, so it can itself launch subagents)     |
| `settings.json` allow/ask/deny            | `opencode.json` `permission.bash` / `edit` / `read` / `webfetch` (last matching rule wins)       |
| `Explore` agent, `Agent` tool, `AskUserQuestion` | `explore` subagent, `task` tool, `question` tool                                          |
| `attribution` setting                     | no equivalent; the "No AI attribution" rule in `AGENTS.md` applies                               |
| `argument-hint` frontmatter               | dropped                                                                                          |

Tested against OpenCode 2.4.3: all agents load (`opencode debug agents`) with the expected permissions.
