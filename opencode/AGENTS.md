# AGENTS.md

> Stack-agnostic baseline. Sections marked **(fill in)** are project-specific: complete them once after installing this configuration, or let `/onboard` derive them from the repo. Agents read this file first — keep it accurate.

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

## Available commands

| Command                                      | What it does                                                                                                                                                  |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `/wiki <url\|path\|empty>`                   | Ingests a source into the wiki (deep analysis, auto-classification, codebase grep, stubs, index update)                                                       |
| `/autoresearch <topic>`                      | Autonomous web research focused on the project stack; writes wiki notes and, when the research concludes with a decision, a draft ADR                         |
| `/spec <description\|path\|ticket>`          | Generates an implementation-ready spec in `docs/specs/` (ticket input requires an issue-tracker MCP server)                                                   |
| `/implement-spec <path>`                     | Implements a spec end-to-end with TDD, scoped verification and a review pass                                                                                  |
| `/start-project <rough requirements>`        | Project inception: turns rough requirements into a wiki + spec pack, `AGENTS.md` and `DESIGN.md`                                                             |
| `/contract <description\|path\|ticket>`      | Proposes an API contract between a client and a backend by scanning both codebases; produces a `docs/wiki/api/` note                                          |
| `/bug <report>`                              | Investigates and fixes a bug end-to-end: root cause, minimal fix, tests, review                                                                               |
| `/review-diff [focus]`                       | Token-aware review of the current diff only, with a minimal set of specialist reviewers                                                                       |
| `/verify [--types]`                          | Runs scoped checks (lint, format, tests, optionally type-check) on changed files only                                                                         |
| `/commit [hint]`                             | Creates Conventional Commits from the working tree: logical grouping, targeted staging, English, no AI attribution; never pushes                              |
| `/pr [--create] [--draft] [--base <branch>]` | Drafts a pull request title and description from the current branch (Conventional Commits title, no AI attribution); `--create` opens it with `gh` once the branch is pushed |
| `/migrate <description\|spec path\|diff>`    | Plans a safe migration, refactor or API/schema change: order, compatibility, rollback, verification gates. Plan only, no edits                                 |
| `/test-plan <spec path [slice]\|path\|diff>` | Designs the test strategy and edge cases for a spec slice, a file or the diff. Strategy only, no edits                                                        |
| `/onboard [context]`                         | Fills in the `(fill in)` sections of this file for an existing project from its code and a short interview                                                    |
| `/wiki-lint [--fix] [folder\|note]`          | Lints `docs/wiki/`: dangling wikilinks, orphans, index drift, frontmatter, naming, stale notes, convention leaks. `--fix` applies safe mechanical fixes only   |
| `/a11y [--fix] <path\|feature\|diff\|empty>` | Accessibility audit (WCAG 2.2 AA by default, or the project's regulatory reference) with criterion references. Audit-only by default; `--fix` also applies the smallest correct fix per non-conformity, adds tests and runs a review pass |
| `/keyboard-nav <route\|feature\|diff\|empty>` | Drives a real headless browser (Playwright + axe-core) to audit keyboard navigation at runtime. Report-only. Tooling is installed globally, never as project dependencies |
| `/critique <path\|feature\|diff\|empty>`     | UI/UX critique (scored heuristics, severity, personas, AI-slop patterns) grounded in `PRODUCT.md` and `DESIGN.md`. Diagnosis only                             |
| `/design-init [context]`                     | Creates or updates `PRODUCT.md` (product truth) and `DESIGN.md` (the visual system as it exists) from the code and a short interview                         |

UI-related commands (`/a11y`, `/keyboard-nav`, `/critique`, `/design-init`) only make sense for projects with a user interface.

## Skills

Shared conventions live in `.claude/skills/` and are loaded by the commands and agents that need them. The sections below are the short version; the skill has the full rules.

| Skill                  | Holds                                                                                        |
| ---------------------- | -------------------------------------------------------------------------------------------- |
| `wiki-conventions`     | Wiki note rules, folders, templates, frontmatter, ADRs, index, pre-delivery checklist        |
| `spec-format`          | Spec format, status lifecycle, acceptance criteria, slices, specialist report headings       |
| `conventional-commits` | Commit message and pull request title format, no AI attribution                              |
| `wcag-reference`       | Accessibility reference standard, citation and severity rules, per-area checklist            |

If a rule in this file differs from a skill, this file wins: it is the project's own.

## Spec system

Specs live in `docs/specs/`. They are ephemeral task-level documents (one per feature/task), complementary to the wiki. The wiki is permanent knowledge; specs drive implementation.

| File                      | Purpose                              |
| ------------------------- | ------------------------------------ |
| `docs/specs/_template.md` | Template — copy to create a new spec |
| `docs/specs/<slug>.md`    | Active spec for a task               |

**Status lifecycle:** `draft` → `ready` → `in-progress` → `done`

- Write the spec manually or via `/spec <description>`, review it, set `status: ready`
- Hand off with `/implement-spec docs/specs/<slug>.md`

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

If an issue-tracker MCP server (Jira, Linear, GitHub Issues…) is configured for the project, `/spec` and `/contract` can take a ticket reference and read its title, description, acceptance criteria and sub-tasks. Tickets are only a source of input: their identifiers never appear in specs or wiki notes.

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

Commits are allowed: create them when the user asks for one, or when the task explicitly includes committing (`/commit` and `/pr` apply the rules below). Never push unless asked. Stage only the files that belong to the change, and keep each commit a single logical change.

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
