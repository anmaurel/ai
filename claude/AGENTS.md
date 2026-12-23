# AGENTS.md

> Stack-agnostic baseline. Sections marked **(fill in)** are project-specific: complete them once after installing this configuration, or let the `onboard` playbook derive them from the repo. Agents read this file first — keep it accurate.

## Project overview (fill in)

- Purpose: <one or two sentences>
- Stack / runtime / package manager: <e.g. language, framework, build tool>
- Repository layout: <top-level folders and what lives in them>
- Related repositories (optional): <name → local path, e.g. backend services consumed by this project>

## Language

**Always write in English**, whatever language the conversation is in:

- documentation (README, wiki notes, ADRs, specs, `AGENTS.md`, `DESIGN.md`, `PRODUCT.md`)
- commit messages (subject, body and footers) and pull request titles/descriptions
- code comments, when a comment is justified (see "Code generation")
- identifiers: names of files, branches, variables, functions, types, tests

User-facing strings of the product (UI copy, translations) follow the product's own locales, not this rule.

## Project Wiki

**Before answering any question about a feature, an API, or a technical decision: read `docs/wiki/_Index.md` and the relevant notes in `docs/wiki/` first.**

The knowledge base lives in `docs/wiki/`. It is the source of truth for feature specs, API documentation, architecture patterns, and ADRs.

| Folder                    | Content                              | Template                         |
| ------------------------- | ------------------------------------ | -------------------------------- |
| `docs/wiki/features/`     | Functional specs per feature         | `Templates/feature-note.md`      |
| `docs/wiki/api/`          | APIs consumed or exposed             | `Templates/api-note.md`          |
| `docs/wiki/architecture/` | Patterns, technical decisions, tools | `Templates/architecture-note.md` |
| `docs/wiki/decisions/`    | ADRs (Architecture Decision Records) | `Templates/decision-note.md`     |

Global index: `docs/wiki/_Index.md`

## Automatic workflow

There are no slash commands. **When the user asks to build, change, fix, review, audit, document or plan something, load the `auto-workflow` skill first and follow it.** It routes the request to a playbook (the `playbooks/` folder of that skill) and, for a feature or a bug, runs the whole chain without stopping:

`feature: worktree → spec (auto-approved) → TDD implementation → scoped verification → review → commits → rebase, squash, push to the base branch`
`bug: worktree → root cause → minimal fix + test → scoped verification → commits → rebase, squash, push to the base branch`

There is no pull request: each task ends as one squashed Conventional Commit on the base branch. The work happens in a temporary worktree, so your own working tree is never touched.

The chain asks the user only when blocked (missing input, a specialist's **Decision needed** with no safe default, an action outside the guardrails). Everything else is settled by the `decision-maker` agent, which reads the code, the wiki decisions and the need, and records each choice with its justification in the spec or the final report.

| Playbook                                                                              | What it does                                                                                       |
| ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| `spec`, `implement-spec`, `bug`, `verify`, `review-diff`, `commit`, `pr`              | The delivery pipeline steps; each can also be requested alone                                      |
| `wiki`, `autoresearch`, `wiki-lint`, `contract`                                       | Wiki ingestion, web research, wiki health check, API contract proposal                             |
| `start-project`, `onboard`, `design-init`                                             | Project inception, filling in this file for an existing project, `PRODUCT.md` / `DESIGN.md`        |
| `a11y`, `keyboard-nav`, `critique`                                                    | Accessibility audit (fix on request), runtime keyboard audit, UI/UX critique                       |
| `migrate`, `test-plan`                                                                | Migration plan, test strategy (plans only, no edits)                                               |

UI-related playbooks (`a11y`, `keyboard-nav`, `critique`, `design-init`) only make sense for projects with a user interface.

## Skills

Shared conventions live in `.claude/skills/` and are loaded by the playbooks and agents that need them. The sections below are the short version; the skill has the full rules.

| Skill                  | Holds                                                                                        |
| ---------------------- | -------------------------------------------------------------------------------------------- |
| `wiki-conventions`     | Wiki note rules, folders, templates, frontmatter, ADRs, index, pre-delivery checklist        |
| `spec-format`          | Spec format, status lifecycle, acceptance criteria, slices, specialist report headings       |
| `conventional-commits` | Commit message and pull request title format, no AI attribution                              |
| `wcag-reference`       | Accessibility reference standard, citation and severity rules, per-area checklist            |
| `auto-workflow`        | Request routing, autonomy policy, guardrails, feature and bug pipelines, and the playbooks   |

If a rule in this file differs from a skill, this file wins: it is the project's own.

## Spec system

Specs live in `docs/specs/`. They are ephemeral task-level documents (one per feature/task), complementary to the wiki. The wiki is permanent knowledge; specs drive implementation.

| File                      | Purpose                              |
| ------------------------- | ------------------------------------ |
| `docs/specs/_template.md` | Template — copy to create a new spec |
| `docs/specs/<slug>.md`    | Active spec for a task               |

**Status lifecycle:** `draft` → `ready` → `in-progress` → `done`

- The automatic workflow writes the spec (`draft`), sets `ready` itself once its reviewers report nothing blocking, then implements it (`in-progress` → `done`)
- A spec written by hand is set to `ready` by its author and implemented by asking for it

### Spec conventions

- Language: English
- Naming: lowercase, hyphens — e.g. `add-order-export.md`
- **No personal names** and **no issue-tracker references** (ticket IDs) — anywhere (filename, title, body)
- Link wiki notes via `[[filename]]` wikilinks (no extension, no relative paths)
- Criteria must be concrete and testable — not vague intentions

### Wiki conventions

- Language: English
- Internal links: always `[[filename]]` wikilinks, never relative Markdown paths
- Naming: lowercase, hyphens — e.g. `payment-provider-api.md`, `authentication-sso.md`
- ADRs: `adr-001-<slug>.md`, status in frontmatter (`draft | accepted | rejected | superseded`)
- Never delete a note — set `status: superseded` and create a new one if obsolete
- **No personal names** and **no issue-tracker references** anywhere in notes

## Issue tracker integration (optional)

If an issue-tracker MCP server (Jira, Linear, GitHub Issues…) is configured for the project, the `spec` and `contract` playbooks can take a ticket reference and read its title, description, acceptance criteria and sub-tasks. Tickets are only a source of input: their identifiers never appear in specs or wiki notes.

Document here the ticket key format and the MCP server in use (fill in, or delete this section).

## Code intelligence (optional)

If a code-intelligence MCP server (symbol index, LSP bridge…) is configured, prefer it over repeated grep/read for "where is X", "what calls X", "what breaks if X changes" questions, and use grep/read only to confirm details. Delete this section if none is configured.

## Development commands (fill in)

List the exact commands agents should use. Prefer commands that can be scoped to a file or a directory.

- Install: `<cmd>`
- Run / dev server: `<cmd>`
- Build: `<cmd>`
- Lint / format (full, read-only check): `<cmd>`
- Lint / format (scoped to files): `<cmd> <files>`
- Tests (full): `<cmd>`
- Tests (single file or directory): `<cmd> <path>`
- Type-check (if applicable): `<cmd>`

## Code style and conventions (fill in)

- Formatter / linter and their config files
- Naming conventions (files, modules, types, functions, variables)
- Project structure conventions and where new code goes
- Error handling and logging conventions
- Accessibility, i18n, security conventions when relevant

## Testing (fill in)

- Test framework(s) and where tests live (mirror the source tree when possible)
- Conventions for mocks, fixtures and test data
- Coverage expectations

## Code generation

Generated code must **not** contain inline comments, block comments, or doc comments, unless a comment explains a non-obvious *why* that no name can carry. Self-documenting names first. Any comment that is written is in English.

## Post-implementation workflow

After every feature or bug fix, run these two steps **sequentially** before considering the task done:

1. **Tests** — identify modified files, create/update tests (mirroring the source tree), and verify that the targeted tests pass. If several sub-projects are involved, run the relevant suite of each one touched.
2. **Review** — re-read all modified files (implementation + tests): type consistency, `AGENTS.md` conventions, no regression, business-logic correctness. Return a list of issues or confirm everything is clean.

**Scoped verification only, never a full-suite rerun:** after implementing, or after a background agent or subagent reports done, verify against the modified files only — targeted tests, linter on the changed files, type-check filtered to the touched paths. Never run the full test suite, a full lint, or a project-wide type-check as part of implementation or review — CI and pre-push hooks already cover the full-repo check, and running it is a major source of unnecessary token spend.

## Git commits

The automatic workflow works in a temporary worktree on a feature branch (`<type>/<slug>`), commits there, rebases on the fresh base branch, squashes the task into one commit and pushes it to the base branch itself. Stage only the files that belong to the change.

- The only push is a fast-forward of the base branch: `git push origin HEAD:<base>`. Never force-push, never delete a remote branch, never skip hooks. A rejected push (moved base, branch protection) stops the chain and keeps the worktree.
- A pull request is opened only when the user explicitly asks for one.
- Outside the automatic workflow, commit and push only when the user asks.

### Format — Conventional Commits 1.0.0

Every commit message follows [Conventional Commits v1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):

```
<type>[optional scope][!]: <description>

[optional body]

[optional footer(s)]
```

- **Types:** `feat` (new feature, SemVer MINOR), `fix` (bug fix, SemVer PATCH), plus `build`, `chore`, `ci`, `docs`, `style`, `refactor`, `perf`, `test`, `revert`.
- **Scope** (optional): a noun in parentheses naming the affected area, e.g. `feat(orders): ...`.
- **Language:** the whole message (type excepted) is in English, even if the conversation or the code base is not.
- **Description:** imperative mood, lowercase, no trailing period, max 100 characters, directly after the `: `.
- **Body** (optional): separated by a blank line; explains the *why* and the context, not the diff.
- **Breaking changes:** add `!` before the colon and/or a `BREAKING CHANGE: <description>` footer (SemVer MAJOR).
- **Footers** (optional): `token: value` or `token #value` form, e.g. `Refs: #123`, `Reviewed-by: ...`.

```
feat(orders): add pagination to the order list
fix: resolve scroll handling in the events timeline
refactor(auth)!: drop support for legacy session tokens

BREAKING CHANGE: sessions created before v2 are no longer accepted.
```

### No AI attribution

Commit messages (and pull request descriptions) must **not** mention Claude, Anthropic, any other AI model or tool, nor contain `Co-Authored-By:` trailers or "Generated with…" lines for an AI. The author is the user alone. If the harness proposes such a line, omit it.

If the project has its own commit format, replace this section accordingly (fill in).

## Worktrees and environments (fill in)

Anything an agent needs to know to bootstrap a fresh checkout or worktree (install steps for each sub-project, required env vars, pre-push hook requirements).

## CI/CD (fill in)

Pipeline stages, branch → environment mapping, manual deployment steps.
