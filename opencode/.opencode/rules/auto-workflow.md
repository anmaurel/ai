# Automatic workflow

This file is loaded on its own, whatever the project's `CLAUDE.md` or `AGENTS.md` contain.

There are no slash commands. **Any request that asks to build, add, change, refactor or fix something in this project, or that edits its files, starts the automatic workflow: load the `auto-workflow` skill first and follow it.** The same goes for requests to review, audit, document or plan. Do not wait for the user to say "commit" or "push": the chain does it. The only way to skip it is an explicit instruction such as "do not commit" or "just show me".

The skill routes the request to a playbook (the `playbooks/` folder of that skill) and, for a feature or a bug, runs the whole chain without stopping:

`feature: worktree → spec (auto-approved) → TDD implementation → scoped verification → review → commits → rebase, squash, push to the base branch`
`bug: worktree → root cause → minimal fix + test → scoped verification → commits → rebase, squash, push to the base branch`

There is no pull request: each task ends as one squashed Conventional Commit on the base branch. The work happens in a temporary worktree, so the user's own working tree is never touched.

The chain asks the user only when blocked (missing input, a decision the `decision-maker` agent escalates, an action outside the guardrails). Everything else is settled by the `decision-maker` agent, which reads the code, the wiki decisions and the need, and records each choice in the spec or the final report.

| Playbook                                                                 | What it does                                                                |
| ------------------------------------------------------------------------ | --------------------------------------------------------------------------- |
| `spec`, `implement-spec`, `bug`, `verify`, `review-diff`, `commit`, `pr` | The delivery pipeline steps; each can also be requested alone               |
| `wiki`, `autoresearch`, `wiki-lint`, `contract`                          | Wiki ingestion, web research, wiki health check, API contract proposal      |
| `start-project`, `onboard`, `design-init`                                | Project inception, filling in `AGENTS.md`, `PRODUCT.md` / `DESIGN.md`       |
| `a11y`, `keyboard-nav`, `critique`                                       | Accessibility audit (fix on request), keyboard audit, UI/UX critique        |
| `migrate`, `test-plan`                                                   | Migration plan, test strategy (plans only, no edits)                        |

UI-related playbooks only make sense for projects with a user interface.

## Git

The automatic workflow works in a temporary worktree on a feature branch (`<type>/<slug>`), commits there, rebases on the fresh base branch, squashes the task into one commit and pushes it to the base branch itself. Stage only the files that belong to the change.

- The only push is a fast-forward of the base branch: `git push origin HEAD:<base>`. A rejected push (moved base, branch protection) stops the chain and keeps the worktree.
- A pull request is opened only when the user explicitly asks for one.
- Commit messages follow Conventional Commits, in English, with no AI attribution (the `conventional-commits` skill and the "Git commits" section of `AGENTS.md`, when the project has one).
- If the project defines its own commit or branching rules, they win over this file.
