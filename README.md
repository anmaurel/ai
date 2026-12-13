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
    C -->|"read"| W["docs/wiki/<br/>permanent knowledge"]
    C -->|"read and write"| S["docs/specs/<br/>task-level specs"]
    C -->|"edit and test"| CODE["Your code"]
    C -->|"launch"| AG["Specialist agents<br/>reviewers, auditors, planners"]
    AG -->|"report back"| C
    ST["settings.json or opencode.json<br/>permissions"] -.->|"guard"| C
```

- **`AGENTS.md`**: the single entry point. Commands and agents never hardcode a stack; they read the commands and conventions from it.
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
    DONE --> COMMIT(["/commit then /pr<br/>Conventional Commits"])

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
6. **Commit** with `/commit` when you ask for it: logical commits, targeted staging, Conventional Commits, in English, no AI attribution. `/pr` then drafts the pull request title and description (`--create` opens it with `gh`); neither ever pushes.

Around this flow: `/onboard` prepares an existing project once, `/migrate` and `/test-plan` give a plan or a test strategy before a risky change, and `/wiki-lint` keeps `docs/wiki/` healthy.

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

### Command orchestration

```mermaid
flowchart LR
    IS["/implement-spec"] --> SL["spec-slicer"]
    IS --> TI["tdd-implementer<br/>one per slice"]
    IS --> DP["diff-preparer"]
    IS --> TS["test-strategist"]
    IS --> MP["migration-planner"]
    IS --> RV["Reviewers, picked by trigger<br/>product, architecture, api-contract,<br/>security, accessibility, design,<br/>performance, dependency, docs, code"]
    DP --> RV
    SP["/spec"] --> SL
    SP --> TS
    SP --> MP
    SP --> RV
    SJ["/start-project"] --> SL
    SJ --> MP
    SJ --> RV
    RD["/review-diff"] --> DP
    RD --> RV
    BG["/bug"] --> CR["code-reviewer"]
    AY["/a11y"] --> AA["a11y-auditor"]
    AY --> AR["accessibility-reviewer"]
    MG["/migrate"] --> MP
    TP["/test-plan"] --> TS
    KN["/keyboard-nav"] --> KA["keyboard-nav-auditor"]
    CT["/critique"] --> DC["design-critic"]
```

Each command runs in your session and orchestrates the specialists it needs; it picks reviewers from the triggers present in the diff and never runs more than a handful at once. Specialists are read-only (except `tdd-implementer`), only see what the command hands them, and return a report. Commands without an arrow (`/wiki`, `/autoresearch`, `/contract`, `/onboard`, `/design-init`, `/verify`, `/wiki-lint`, `/commit`, `/pr`) do their work themselves, using `Explore` for broad searches.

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

Existing files are skipped, never overwritten. Then fill in the `(fill in)` sections of the project's `AGENTS.md` (stack, commands, conventions, testing, CI) — every agent reads it to adapt to the project. On an existing project, run `/onboard` to derive them from the code and a short interview.

### Commands

| Command            | Specialists launched   | Purpose                                                              |
| ------------------ | ---------------------- | -------------------------------------------------------------------- |
| `/wiki`            | `Explore`              | Ingest a source (URL, file, pasted text) into `docs/wiki/`           |
| `/autoresearch`    | `Explore`              | Web research on a technical topic, written into the wiki             |
| `/start-project`   | `spec-slicer`, reviewers, `migration-planner` | Rough requirements → wiki + spec pack + `AGENTS.md` / `DESIGN.md` |
| `/spec`            | `spec-slicer`, reviewers, `migration-planner`, `test-strategist` | Description or ticket → implementation-ready spec |
| `/implement-spec`  | `spec-slicer`, `tdd-implementer`, `diff-preparer`, reviewers, `test-strategist`, `migration-planner` | Spec → TDD implementation, scoped verification, review |
| `/contract`        | `Explore`              | Client/backend API contract proposal grounded in both codebases      |
| `/bug`             | `Explore`, `code-reviewer` | Root-cause analysis, minimal fix, tests, review                  |
| `/review-diff`     | `diff-preparer`, reviewers | Review of the current diff with a minimal set of specialist reviewers |
| `/verify`          | —                      | Scoped lint/format/test checks on changed files only                 |
| `/a11y [--fix]`    | `a11y-auditor`, `accessibility-reviewer` | Accessibility audit (WCAG 2.2 AA, or the project's regulatory reference); `--fix` also fixes, tests and reviews |
| `/keyboard-nav`    | `keyboard-nav-auditor` | Runtime keyboard-navigation audit with Playwright + axe-core         |
| `/critique`        | `design-critic`        | UI/UX critique grounded in `PRODUCT.md` / `DESIGN.md`                |
| `/design-init`     | `Explore`              | Create or update `PRODUCT.md` and `DESIGN.md`                        |
| `/onboard`         | `Explore`              | Fill in the `(fill in)` sections of `AGENTS.md` for an existing project (code exploration + short interview) |
| `/migrate`         | `migration-planner`    | Migration / refactor / API-schema change plan: order, compatibility, rollback, gates (plan only) |
| `/test-plan`       | `test-strategist`      | Test strategy and edge cases for a spec slice, a file or the diff (strategy only) |
| `/wiki-lint [--fix]` | —                    | Wiki health check: dangling `[[wikilinks]]`, orphans, index drift, frontmatter, naming, stale notes, convention leaks; `--fix` applies safe mechanical fixes only |
| `/commit`          | —                      | Conventional Commits from the working tree: logical grouping, targeted staging, never pushes |
| `/pr [--create]`   | —                      | Pull request title and description from the branch; `--create` opens it with `gh` once the branch is pushed |

The reviewers (`product`, `architecture`, `api-contract`, `security`, `accessibility`, `design`, `performance`, `dependency`, `docs`, `code`), `spec-slicer`, `diff-preparer`, `test-strategist`, `migration-planner`, `tdd-implementer`, `a11y-auditor`, `keyboard-nav-auditor` and `design-critic` are the specialist agents in `.claude/agents/`.

UI-related commands only apply to projects with a user interface.

### Design choices

- **No stack assumptions.** Tooling commands come from the "Development commands" section of `AGENTS.md`; agents never hardcode a package manager, framework or linter.
- **Commands orchestrate, agents are narrow specialists.** A command holds the workflow, the rules and the report format, runs in your session, writes the files and launches the specialists it needs. An agent does one job (review, audit, plan, slice, implement one slice), carries its own tools and permission scope, and returns a report. This is the layout of Anthropic's own plugins (`feature-dev`, `code-review`).
- **The command talks to you.** A Claude Code subagent cannot ask the user questions, so a command never delegates its whole workflow to a subagent: it asks with `AskUserQuestion` itself (at most 4 questions per round, likely answer first), and a specialist that is blocked reports it under "Decision needed" instead of asking. `scripts/generate-opencode.py` rejects a command that declares `agent:`, `context:` or `interactive:`.
- **Scoped verification.** Agents verify changed files only and never run full suites, linters or type-checks; CI covers the full run.
- **Commits allowed, Conventional Commits, no AI attribution.** `git add`/`git commit` are allowed; `AGENTS.md` requires [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) messages and forbids any mention of Claude or another model. `settings.json` also sets `attribution` to empty strings so Claude Code appends no `Co-Authored-By` trailer to commits nor "Generated with" line to PR descriptions. `git push` and `git reset --hard` stay denied; remove those entries if you prefer otherwise. `/commit` and `/pr` never push: with `--create`, `/pr` stops and asks you to push the branch first.
- **Optional MCP integrations.** Commands run in your session, so `/spec` and `/contract` see every tool of the session, including an issue-tracker MCP server (Jira, Linear, GitHub Issues…) if you configure one, and a code-intelligence MCP server is used when present. Specialist agents have fixed `tools:` lists: add the tool names there if you want them to use such a server.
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
| agent                                     | `mode: subagent`                                                                                 |
| command (workflow in the main session)    | command in the default agent; its edits fall under the global `opencode.json` `edit` rules, the per-agent edit scopes of the old design have no equivalent |
| `settings.json` allow/ask/deny            | `opencode.json` `permission.bash` / `edit` / `read` / `webfetch` (last matching rule wins)       |
| `Explore` agent, `Agent` tool, `AskUserQuestion` | `explore` subagent, `task` tool, `question` tool                                             |
| `attribution` setting                     | no equivalent; the "No AI attribution" rule in `AGENTS.md` applies                               |
| `argument-hint` frontmatter               | dropped                                                                                          |
| `allowed-tools`, `model`, `disable-model-invocation` command frontmatter | not used by this configuration, and dropped if added |

Tested against OpenCode 2.4.3: all agents load (`opencode debug agents`) with the expected permissions.
