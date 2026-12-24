# ai

Reusable AI-assistant configuration, kept stack-agnostic so it can be dropped into any project. This branch is the **fully automatic variant**: no slash commands, one plain request runs the whole chain and lands one squashed commit on the base branch, with no pull request.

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
    P1 --> F["AGENTS.md to fill in<br/>agents, skills, settings<br/>docs/specs and docs/wiki"]
    P2 --> F
```

Edit `claude/` only, regenerate `opencode/`, commit both. Once installed in a project, fill in the `(fill in)` sections of its `AGENTS.md`: every agent reads it to learn the stack, the tooling commands and the conventions.

### What lands in your project

```mermaid
flowchart TB
    A["AGENTS.md<br/>stack, conventions, entry point"] -->|"load on any request"| W0["Skill auto-workflow<br/>routing, autonomy policy, guardrails"]
    W0 -->|"read when the step starts"| PB["Playbooks<br/>spec, implement-spec, bug, verify, commit, pr ..."]
    PB -->|"read"| W["docs/wiki/<br/>permanent knowledge"]
    PB -->|"read and write"| S["docs/specs/<br/>task-level specs"]
    PB -->|"edit and test"| CODE["Your code"]
    PB -->|"launch"| AG["Specialist agents<br/>reviewers, auditors, planners"]
    AG -->|"report back"| PB
    PB -->|"load"| SK["Skills<br/>shared conventions and references"]
    AG -.->|"preload"| SK
    ST["settings.json or opencode.json<br/>permissions"] -.->|"guard"| PB
```

- **No slash commands.** You describe the goal in plain language ("add an order export", "the login page crashes when the email is empty"); the main session routes it to the right playbook, or runs the whole delivery chain.
- **`.claude/rules/auto-workflow.md`**: the trigger. Loaded on its own by Claude Code (and listed in `opencode.json` `instructions` for OpenCode), so it works even in a project whose `CLAUDE.md` or `AGENTS.md` already exist and were not touched. Any request that builds, changes or fixes something starts the chain; nothing has to ask for a commit or a push.
- **`AGENTS.md`**: the stack and the conventions every playbook and agent reads (fill in once per project).
- **Skill `auto-workflow`**: `SKILL.md` has the routing table, the autonomy policy, the guardrails and the two pipelines. `playbooks/<name>.md` holds one procedure each and is read only when its step starts, so the context stays small.
- **Other skills**: the conventions that several playbooks and agents share (wiki, specs, commits, accessibility), written once and loaded on demand.
- **`docs/wiki/`**: permanent knowledge (features, APIs, architecture, ADRs), fed by the `wiki`, `autoresearch` and `contract` playbooks.
- **`docs/specs/`**: one ephemeral spec per task, written and consumed by the pipeline.
- **Permissions**: read-only git, commits and worktrees allowed, the only push is a fast-forward of the base branch, force pushes and destructive commands denied.

### Automatic workflow

```mermaid
flowchart TD
    REQ(["Plain request"]) --> ROUTE{"Intent"}
    ROUTE -->|"build or change"| PRE["Preflight<br/>temporary worktree and feature branch"]
    ROUTE -->|"bug"| PREB["Preflight"]
    ROUTE -->|"one narrow job"| ONE["Single playbook, then stop<br/>wiki, a11y, review-diff, migrate ..."]
    PRE --> TRI{"Triage"}
    TRI -->|"trivial"| IMPL
    TRI -->|"small or large"| SPEC["spec playbook<br/>draft, then ready automatically"]
    SPEC --> IMPL["implement-spec<br/>TDD in slices"]
    PREB --> BUG["bug playbook<br/>root cause, smallest fix, test, review"]
    IMPL --> VER["verify, scoped<br/>2 fix rounds max"]
    BUG --> VER
    VER --> REV["review-diff<br/>2 fix rounds max"]
    REV --> COM["commit<br/>Conventional Commits"]
    COM --> INT["Integrate<br/>rebase on base, squash into one commit,<br/>push to base, remove worktree"]
    INT --> DONE(["Report: commit on base, decisions, checks, risks"])
    BLOCK{{"Blocked?<br/>missing input, Decision needed<br/>with no safe default"}} -.->|"AskUserQuestion, then resume"| ROUTE
```

The chain runs without stopping. It asks you only when it is blocked: missing input it cannot infer, a specialist's **Decision needed** with no safe default, or an action outside the guardrails. Every other ambiguity is decided and recorded as an assumption in the spec or the final report. Verification and review fixes are capped at 2 rounds each; if something still fails, nothing is committed and the failing output is reported.

Guardrails that are never relaxed: work only in a temporary worktree, the only push is a fast-forward of the base branch (`git push origin HEAD:<base>`), no force push, no remote deletion, no hook skipping, targeted staging only, no secrets, scoped verification only, English everywhere, no AI attribution.

### Spec lifecycle

```mermaid
stateDiagram-v2
    [*] --> draft: spec playbook
    draft --> ready: no blocking review item
    ready --> in_progress: implement-spec
    in_progress --> done: scoped verification and review pass
    done --> [*]
```

### Playbook orchestration

```mermaid
flowchart LR
    IS["implement-spec"] --> SL["spec-slicer"]
    IS --> TI["tdd-implementer<br/>one per slice"]
    IS --> DP["diff-preparer"]
    IS --> TS["test-strategist"]
    IS --> MP["migration-planner"]
    IS --> RV["Reviewers, picked by trigger<br/>product, architecture, api-contract,<br/>security, accessibility, design,<br/>performance, dependency, docs, code"]
    DP --> RV
    SP["spec"] --> SL
    SP --> TS
    SP --> MP
    SP --> RV
    SJ["start-project"] --> SL
    SJ --> MP
    SJ --> RV
    RD["review-diff"] --> DP
    RD --> RV
    BG["bug"] --> CR["code-reviewer"]
    AY["a11y"] --> AA["a11y-auditor"]
    AY --> AR["accessibility-reviewer"]
    MG["migrate"] --> MP
    TP["test-plan"] --> TS
    KN["keyboard-nav"] --> KA["keyboard-nav-auditor"]
    CT["critique"] --> DC["design-critic"]
```

Each playbook runs in your session and orchestrates the specialists it needs; it picks reviewers from the triggers present in the diff and never runs more than a handful at once. Specialists are read-only (except `tdd-implementer`), only see what the playbook hands them, and return a report. Playbooks without an arrow (`wiki`, `autoresearch`, `contract`, `onboard`, `design-init`, `verify`, `wiki-lint`, `commit`, `pr`) do their work themselves, using `Explore` for broad searches.

## Claude Code

`claude/` mirrors the root of a project:

```
claude/
├── CLAUDE.md                  # imports AGENTS.md
├── AGENTS.md                  # project instructions skeleton, entry point of the automatic workflow
├── install.sh                 # copies everything into a target project (never overwrites)
├── .claude/
│   ├── settings.json          # permissions: read-only git, fast-forward push of the base branch only, no force push, no destructive commands
│   ├── rules/                 # auto-workflow.md: the trigger, loaded on its own
│   ├── agents/                # sub-agents
│   └── skills/                # auto-workflow (+ playbooks/) and shared knowledge (conventions, references)
└── docs/
    ├── specs/_template.md     # spec template
    └── wiki/                  # knowledge base skeleton (index + note templates)
```

### Install

```bash
./claude/install.sh /path/to/your/project
```

Existing files are never overwritten, with three exceptions that only add: an existing `.claude/settings.json` gets the missing permission entries merged in (nothing is removed, the list of additions is printed), an existing `CLAUDE.md` gets an `@AGENTS.md` line appended when it does not import it (Claude Code reads `CLAUDE.md`, not `AGENTS.md`), and an existing `opencode.json` gets the `instructions` entry (its permissions are not merged: copy them by hand). Merging needs `python3`. Then fill in the `(fill in)` sections of the project's `AGENTS.md` (stack, commands, conventions, testing, CI) — every agent reads it to adapt to the project. On an existing project, ask Claude to "onboard" the project: the `onboard` playbook derives them from the code and a short interview.

### Playbooks

Ask in plain language; the main session picks the playbook. Options that used to be flags are read from the request ("and fix it", "also type-check").

| Playbook          | Specialists launched   | Purpose                                                              |
| ----------------- | ---------------------- | -------------------------------------------------------------------- |
| `wiki`            | `Explore`              | Ingest a source (URL, file, pasted text) into `docs/wiki/`           |
| `autoresearch`    | `Explore`              | Web research on a technical topic, written into the wiki             |
| `start-project`   | `spec-slicer`, reviewers, `migration-planner` | Rough requirements → wiki + spec pack + `AGENTS.md` / `DESIGN.md` |
| `spec`            | `spec-slicer`, reviewers, `migration-planner`, `test-strategist` | Description or ticket → implementation-ready spec |
| `implement-spec`  | `spec-slicer`, `tdd-implementer`, `diff-preparer`, reviewers, `test-strategist`, `migration-planner` | Spec → TDD implementation, scoped verification, review |
| `contract`        | `Explore`              | Client/backend API contract proposal grounded in both codebases      |
| `bug`             | `Explore`, `code-reviewer` | Root-cause analysis, minimal fix, tests, review                  |
| `review-diff`     | `diff-preparer`, reviewers | Review of the current diff with a minimal set of specialist reviewers |
| `verify`          | —                      | Scoped lint/format/test checks on changed files only                 |
| `a11y`            | `a11y-auditor`, `accessibility-reviewer` | Accessibility audit (WCAG 2.2 AA, or the project's regulatory reference); on request also fixes, tests and reviews |
| `keyboard-nav`    | `keyboard-nav-auditor` | Runtime keyboard-navigation audit with Playwright + axe-core         |
| `critique`        | `design-critic`        | UI/UX critique grounded in `PRODUCT.md` / `DESIGN.md`                |
| `design-init`     | `Explore`              | Create or update `PRODUCT.md` and `DESIGN.md`                        |
| `onboard`         | `Explore`              | Fill in the `(fill in)` sections of `AGENTS.md` for an existing project (code exploration + short interview) |
| `migrate`         | `migration-planner`    | Migration / refactor / API-schema change plan: order, compatibility, rollback, gates (plan only) |
| `test-plan`       | `test-strategist`      | Test strategy and edge cases for a spec slice, a file or the diff (strategy only) |
| `wiki-lint`       | —                      | Wiki health check: dangling `[[wikilinks]]`, orphans, index drift, frontmatter, naming, stale notes, convention leaks; fixes safe mechanical issues on request |
| `commit`          | —                      | Conventional Commits from the working tree: logical grouping, targeted staging |
| `pr`              | —                      | Pull request title and description from the branch, only on explicit request; with `--create` it pushes the branch and opens the pull request with `gh` |

The reviewers (`product`, `architecture`, `api-contract`, `security`, `accessibility`, `design`, `performance`, `dependency`, `docs`, `code`), `spec-slicer`, `diff-preparer`, `test-strategist`, `migration-planner`, `tdd-implementer`, `a11y-auditor`, `keyboard-nav-auditor`, `design-critic` and `decision-maker` are the specialist agents in `.claude/agents/`.

UI-related playbooks only apply to projects with a user interface.

### Skills

A skill is a folder `.claude/skills/<name>/SKILL.md` that holds knowledge several playbooks and agents need. It is written once, so `wiki` and `wiki-lint` cannot drift apart. The skills are hidden from the `/` menu (`user-invocable: false`) and loaded by name: `AGENTS.md` tells the main session to load `auto-workflow`, a playbook says "load the `x` skill", and an agent lists it in `skills:` so that its content is injected when the agent starts.

| Skill                 | Holds                                                                                                          | Used by                                                                                  |
| --------------------- | -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `auto-workflow`       | Request routing, autonomy policy, guardrails, feature and bug pipelines; `playbooks/` holds one procedure per job | the main session, on every request                                                    |
| `wiki-conventions`    | Mandatory note rules, folder and template per type, frontmatter, ADRs, index, how to read the wiki, checklist  | `wiki`, `autoresearch`, `contract`, `spec`, `start-project`, `wiki-lint`                |
| `spec-format`         | Spec template rules, status lifecycle, acceptance criteria, slices, ownership table, specialist report headings | `spec`, `start-project`, `implement-spec`                                                |
| `conventional-commits`| Commit and pull request title format, English, no AI attribution                                               | `commit`, `pr`, `onboard`                                                                |
| `wcag-reference`      | Reference standard choice, citation and severity rules; the per-area checklist is a supporting file read only for a full audit | `a11y`, `a11y-auditor`                                                |

### Design choices

- **No stack assumptions.** Tooling commands come from the "Development commands" section of `AGENTS.md`; agents never hardcode a package manager, framework or linter.
- **No commands: a skill carries the workflow.** With nothing to type, the procedures have to live somewhere the main session reaches by itself. `AGENTS.md` (always in context) holds a short rule that loads `auto-workflow`; its `SKILL.md` stays small and the playbooks are read one at a time, so a request pays only for the steps it uses. This deliberately breaks the usual "a skill holds knowledge, never a workflow" rule, which exists because commands normally hold the workflow.
- **Autonomous, but bounded.** Ambiguities are decided with a written assumption instead of a question; the chain stops for a missing input, a **Decision needed** without a safe default, or a guardrail. Fix loops are capped at 2 rounds and nothing is committed on a failing check. The spec is approved by the pipeline itself once its reviewers find nothing blocking: the cost is that no human reads it before implementation, so the final report lists every assumption.
- **One agent settles decisions.** Pending decisions (a specialist's **Decision needed**, a spec ambiguity) are grouped and handed to `decision-maker`, a read-only agent that compares the options with the need, `AGENTS.md`, the accepted ADRs and the existing code patterns. It returns a verdict per decision: `Decide` (applied and recorded with `file:line` evidence, confidence and reversibility) or `Escalate` (put to you, recommended option first) when confidence is low and the choice is costly to reverse, when a public contract changes, or when the need and the code contradict each other. Workflow guardrails never go through it.
- **Playbooks orchestrate, agents are narrow specialists.** A playbook holds the steps, the rules and the report format, runs in your session, writes the files and launches the specialists it needs. An agent does one job (review, audit, plan, slice, implement one slice), carries its own tools and permission scope, and returns a report.
- **The main session talks to you.** A Claude Code subagent cannot ask the user questions, so the main session asks with `AskUserQuestion` itself (at most 4 questions per round, likely answer first), and a specialist that is blocked reports it under "Decision needed" instead of asking.
- **Scoped verification.** Agents verify changed files only and never run full suites, linters or type-checks; CI covers the full run.
- **Git: worktree, one squashed commit, push to the base branch, no pull request.** The chain works in a temporary worktree under `.claude/worktrees/`, so your checkout and uncommitted changes are never touched. It commits there as checkpoints, rebases on the fresh base branch, squashes the task into one Conventional Commit and pushes it with `git push origin HEAD:main` (or `master`). A rejected push, a rebase conflict it cannot resolve or a protected branch stops the chain and keeps the worktree for you. There is one worktree per need, not per thread: two threads that pick the same name get a random suffix instead of colliding, and a follow-up on a stopped task resumes its kept worktree instead of creating another. Force pushes, remote deletions, `--no-verify`, `git reset --hard` and `rm -rf` are denied. `AGENTS.md` requires [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) in English and forbids any mention of Claude or another model; `attribution` is set to empty strings so no `Co-Authored-By` trailer is added. Pushing straight to the base branch skips review: if the project needs it, remove the `git push origin HEAD:...` entries from `settings.json` and ask for a pull request explicitly.
- **Optional MCP integrations.** Playbooks run in your session, so `spec` and `contract` see every tool of the session, including an issue-tracker MCP server (Jira, Linear, GitHub Issues…) if you configure one, and a code-intelligence MCP server is used when present. Specialist agents have fixed `tools:` lists: add the tool names there if you want them to use such a server.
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

It installs `.opencode/agents/`, `.opencode/skills/`, `.opencode/rules/`, `opencode.json`, `AGENTS.md` and the `docs/` skeleton (OpenCode reads `AGENTS.md` natively, so `CLAUDE.md` is not copied).

### Translation rules

| Claude Code                               | OpenCode                                                                                         |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------ |
| `name:` frontmatter                       | dropped (the file name is the agent id)                                                          |
| `tools:` list                             | `permission:` — `edit` deny if the agent has no `Write`/`Edit`, `bash` ask + read-only git allowed, `webfetch`/`websearch` ask |
| skill `.claude/skills/<name>/SKILL.md`    | `.opencode/skills/<name>/SKILL.md`, frontmatter reduced to `name` and `description`, supporting files copied |
| `skills:` in an agent                     | no preload in OpenCode: a line at the top of the agent asks it to load the skills with the `skill` tool |
| `Agent(a, b)` in `tools:`                 | `permission.task` allow-list (`"*": deny` + one entry per agent); `task: deny` for leaf agents   |
| agent                                     | `mode: subagent`                                                                                 |
| command (none in this variant)            | no `.opencode/commands/` is generated; the playbooks travel inside the `auto-workflow` skill and run in the default agent, under the global `opencode.json` `edit` rules |
| `.claude/rules/*.md`                      | `.opencode/rules/*.md`, listed in the `instructions` array of `opencode.json`                    |
| `settings.json` allow/ask/deny            | `opencode.json` `permission.bash` / `edit` / `read` / `webfetch` (last matching rule wins)       |
| `Explore` agent, `Agent` tool, `AskUserQuestion` | `explore` subagent, `task` tool, `question` tool                                             |
| `attribution` setting                     | no equivalent; the "No AI attribution" rule in `AGENTS.md` applies                               |
| `argument-hint` frontmatter               | dropped                                                                                          |
| `model` agent frontmatter (`decision-maker` uses `opus`) | dropped: OpenCode uses its configured model |
| `allowed-tools`, `model`, `disable-model-invocation` command frontmatter | not used by this configuration, and dropped if added |

Tested against OpenCode 2.4.3: all agents load (`opencode debug agents`) with the expected permissions. The skills follow the documented OpenCode layout (`.opencode/skills/<name>/SKILL.md`) but have not been loaded in a real OpenCode session yet.
