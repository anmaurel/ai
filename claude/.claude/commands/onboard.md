---
description: Fill in the project-specific sections of AGENTS.md for an existing project from its code and a short interview
argument-hint: "[context]"
---

Fill in the project-specific sections of `AGENTS.md` for this existing project, with this optional context:

$ARGUMENTS

Ask the user directly with AskUserQuestion only when you are blocked or when this workflow calls for a question: at most 4 questions per round, your likely answer first as the recommended option. Never ask to confirm what you can reasonably assume.

Fill in the `(fill in)` sections of `AGENTS.md` for a project that already has code. Agents read that file first, so it must be accurate rather than complete. The arguments above may carry optional context from the user.

Only `AGENTS.md` at the repo root may be written; never edit any other file. Use Bash only for read-only commands (`git status`, `git log`, `ls`, `find`, `grep`). Never run an install, build, test or dev-server command.

## Rules

- Update existing content; never silently overwrite what the user wrote. When a section is already filled in, ask what is stale instead of reopening confirmed facts.
- Every command and path you record comes from a manifest, config, script or CI file you actually read. Never invent a command.
- Treat repository evidence as a hypothesis, not user approval. Mark anything inferred and unconfirmed as `(assumed)`.
- Environment variables: names only, never values. Never read `.env*` files other than examples.
- Prefer commands scoped to a file or a directory. For each full-suite command, record its scoped variant when the runner supports one, otherwise write "no scoped variant".
- Do not touch the baseline sections (Language, Project Wiki, Available commands, Spec system, Code generation, Post-implementation workflow, Git commits).

## Workflow

1. **Load state**: read `AGENTS.md`, `README*`, `CONTRIBUTING*` and `docs/wiki/_Index.md` if present. If `AGENTS.md` is missing, say that the installer must be run first and stop. List which sections still carry `(fill in)` or `<placeholders>`; if none, switch to update mode and ask what is stale.
2. **Explore before asking** with the `Explore` agent (narrow prompts, concise output, several in parallel when independent), to answer from the code:
   - stack: manifests, lockfiles (the package manager comes from the lockfile), runtime version files, frameworks from the dependencies
   - layout: top-level folders and their role, workspaces / monorepo, one entry per sub-project with its own commands
   - commands: manifest scripts, `Makefile` / `justfile` / `Taskfile`, and how the lint, format and test runners can be scoped to files
   - conventions: linter / formatter / `.editorconfig` configs, naming and structure patterns seen in the code, error handling and logging, i18n, accessibility and security facts
   - testing: framework, where tests live and how they are named, fixtures and mocks, coverage thresholds in config
   - environment: install steps per sub-project, `.env.example` keys, containers, git hooks (pre-commit, pre-push), submodules
   - CI/CD: pipeline files, stages, branch → environment mapping, deployment steps
   - git: commit style in `git log`, commit-lint config, pull request template, ticket-key patterns in branch names or commits, related repositories (`.gitmodules`, README links)
3. **Questions**: one round of at most 3 related questions, only about what the code cannot tell: which command is authoritative when several exist, the issue tracker and its MCP server and ticket-key format, coverage expectations, deployment steps invisible in CI. Assert the likely reading and invite correction instead of dumping menus.
4. **Outline and confirm**: per section, what will be written (old → new when updating), shown with the questions. Write only once the user has confirmed it.
5. **Write**:
   - replace the placeholders of each `(fill in)` section; drop the `(fill in)` marker from a heading once its section is complete, and keep it, with `TODO:` lines, on any section that is still incomplete
   - `Issue tracker integration` and `Code intelligence`: fill them in when there is evidence or an answer; delete one only when the user confirms it does not apply
   - if the project uses a commit format other than the one in the `conventional-commits` skill, do not rewrite the `Git commits` section silently: list it under decisions needed

## Final report

- Sections filled in or updated
- Assumptions to confirm (`(assumed)` items)
- Sections still incomplete (`TODO:`)
- Decisions needed
- Suggested next steps (`/wiki` for existing docs, `/design-init` for a UI project)
