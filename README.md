# ai

Reusable AI-assistant configuration, kept stack-agnostic so it can be dropped into any project.

| Folder                       | Content                                                                              |
| ---------------------------- | ------------------------------------------------------------------------------------ |
| `claude/`                    | [Claude Code](https://claude.com/claude-code) project configuration — **source of truth** |
| `opencode/`                  | [OpenCode](https://opencode.ai) clone, **generated** from `claude/` — never edit by hand |
| `AGENTS.md` / `CLAUDE.md`      | Rules for agents working on this repo (regenerate `opencode/` after every change to `claude/`) |
| `scripts/generate-opencode.py` | Generator for `opencode/` (`--check` verifies it is up to date)                    |

## How it works

### From this repo to your project

```mermaid
flowchart LR
    SRC["claude/<br/>source of truth"] -->|"generate-opencode.py"| OC["opencode/<br/>generated"]
    SRC -->|"claude/install.sh"| P1["Your project<br/>Claude Code"]
    OC -->|"opencode/install.sh"| P2["Your project<br/>OpenCode"]
    P1 --> F["AGENTS.md to fill in<br/>agents, commands, settings<br/>docs/specs and docs/wiki"]
    P2 --> F
```

Edit `claude/` only, regenerate `opencode/`, commit both. Once installed in a project, fill in the `(fill in)` sections of its `AGENTS.md`: every agent reads it to learn the stack, the commands and the conventions.

### What lands in your project

```mermaid
flowchart TB
    A["AGENTS.md<br/>stack, commands, conventions"] --> C["Commands<br/>/spec /bug /wiki ..."]
    C -->|"launch"| AG["Agents<br/>orchestrators and specialists"]
    AG -->|"read"| W["docs/wiki/<br/>permanent knowledge"]
    AG -->|"read and write"| S["docs/specs/<br/>task-level specs"]
    AG -->|"edit and test"| CODE["Your code"]
    ST["settings.json or opencode.json<br/>permissions"] -.->|"guard"| AG
```

- **`AGENTS.md`**: the single entry point. Agents never hardcode a stack; they read the commands and conventions from it.
- **`docs/wiki/`**: permanent knowledge (features, APIs, architecture, ADRs), fed by `/wiki`, `/autoresearch` and `/contract`.
- **`docs/specs/`**: one ephemeral spec per task, created by `/spec`, consumed by `/implement-spec`.
- **Permissions**: read-only git, commits allowed, push and destructive commands denied.

### Typical workflow

```mermaid
flowchart TD
    START(["New project"]) --> SP["/start-project<br/>rough requirements"]
    SP --> WIKI
    DOC(["Existing docs, URL, topic"]) --> WI["/wiki or /autoresearch"]
    WI --> WIKI[("docs/wiki/")]
    WIKI --> SPEC["/spec description or ticket"]
    SPEC --> DRAFT["docs/specs/slug.md<br/>status: draft"]
    DRAFT --> REVIEW{"You review"}
    REVIEW -->|"edit the spec"| DRAFT
    REVIEW -->|"status: ready"| IMPL["/implement-spec path"]
    IMPL --> TDD["TDD in slices<br/>RED, GREEN, REFACTOR"]
    TDD --> VER["/verify<br/>scoped checks only"]
    VER --> REV["/review-diff<br/>minimal reviewer set"]
    REV --> DONE["status: done"]
    DONE --> COMMIT(["Commit<br/>Conventional Commits"])

    BUG(["Bug report"]) --> BF["/bug<br/>root cause, fix, tests, review"]
    BF --> COMMIT

    UI(["UI work"]) -.-> UIC["/a11y, /keyboard-nav, /critique"]
    UIC -.-> REV
```

1. **Capture knowledge**: `/start-project` for a new project, or `/wiki` and `/autoresearch` to feed `docs/wiki/`.
2. **Specify**: `/spec "add order export"` (or a ticket reference) writes `docs/specs/add-order-export.md` with acceptance criteria, files, tests and implementation slices. Status starts at `draft`.
3. **Review the spec** yourself, adjust it, then set `status: ready`.
4. **Implement**: `/implement-spec docs/specs/add-order-export.md` sets `in-progress`, implements slice by slice with TDD (in parallel when slices do not share files), then sets `done`.
5. **Check**: `/verify` runs lint, format and tests on the changed files only; `/review-diff` reviews the diff with only the specialists it needs.
6. **Commit** when you ask for it: Conventional Commits, in English, no AI attribution.

For a bug, skip the spec: `/bug "<report>"` finds the root cause, applies the smallest fix, adds a test and runs a review. For UI work, `/a11y [--fix]`, `/keyboard-nav` and `/critique` audit accessibility, runtime keyboard navigation and UX; `/design-init` creates `PRODUCT.md` and `DESIGN.md` that they use as reference.

### Spec lifecycle

```mermaid
stateDiagram-v2
    [*] --> draft: /spec
    draft --> draft: you edit
    draft --> ready: you approve
    ready --> in_progress: /implement-spec
    in_progress --> done: scoped verification passes
    done --> [*]
```

### Agent orchestration

```mermaid
flowchart LR
    SI["spec-implementer"] --> SL["spec-slicer"]
    SI --> TI["tdd-implementer<br/>one per slice"]
    SI --> DP["diff-preparer"]
    DP --> RV
    SI --> RV["Reviewers<br/>product, code, security,<br/>accessibility, design,<br/>performance, dependency, docs"]
    SW["spec-writer"] --> SL
    SW --> RV
    DR["diff-reviewer"] --> DP
    DR --> RV
    BF["bug-fixer"] --> RV
    AF["a11y-fixer"] --> AA["a11y-auditor"]
    AF --> RV
```

Orchestrators pick reviewers from the triggers present in the diff and never run more than a handful at once; reviewers are read-only and only see changed files.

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
