---
name: auto-workflow
description: Fully automatic delivery pipeline and playbooks, with no slash commands. Routes a plain request (build a feature, fix a bug, review, audit, document, plan) to the right playbook and runs the whole chain - branch, spec, TDD implementation, scoped verification, review, commits, push and pull request - without stopping, except on a blocking decision. Use whenever the user asks to build, change, fix, review, audit, document or plan something.
user-invocable: false
---

# Automatic workflow

There are no slash commands in this configuration. The user states a goal in plain language and the main session runs it end to end. The procedures live in `playbooks/<name>.md`: read a playbook only when its step starts, never all at once. Specialists (agents) are launched by the playbooks and return reports; this session owns the dialogue and every write.

## Route the request

Pick the playbook from the intent. A request that names one narrow job runs **only that playbook** and stops after its report: the pipeline below is for requests that ask to build, change or fix something.

| The user asks to…                                                   | Run                                                      |
| ------------------------------------------------------------------- | -------------------------------------------------------- |
| build, add, change or refactor something                            | **Feature pipeline**                                     |
| fix a bug, a regression, an error report                            | **Bug pipeline**                                         |
| write a spec only, without implementing                             | `spec` (stops at status `ready`)                         |
| implement an existing spec                                          | **Feature pipeline** from the implementation step        |
| start a project from rough requirements                             | `start-project`                                          |
| ingest docs or a URL into the wiki / research a topic / lint wiki   | `wiki` / `autoresearch` / `wiki-lint`                    |
| propose an API contract                                             | `contract`                                               |
| fill in `AGENTS.md` for an existing project                         | `onboard`                                                |
| create or update `PRODUCT.md` and `DESIGN.md`                       | `design-init`                                            |
| review the current diff / run the checks on the changed files       | `review-diff` / `verify`                                 |
| commit / draft or open a pull request                               | `commit` / `pr`                                          |
| audit accessibility (and fix when asked) / keyboard / UI critique   | `a11y` / `keyboard-nav` / `critique`                     |
| plan a migration / design a test strategy                           | `migrate` / `test-plan`                                  |

Options that were command flags are read from the request: "and fix it" is `a11y --fix`, "open the PR" is `pr --create`, "also type-check" is `verify --types`. When the intent fits no row, answer normally.

## Autonomy policy

Do not stop to ask, confirm or hand the work back between steps. A playbook that says "ask" or "stop and explain" follows this policy instead.

- **Decide, and write it down.** When an ambiguity has a reasonable default, take it and record it (see `decision-maker` below). Never ask to confirm what you can assume.
- **Ask only when blocked.** Use `AskUserQuestion` (at most 4 questions per round, likely answer first as the recommended option) only for: missing input that cannot be inferred; a **Decision needed** reported by a specialist that changes scope, behavior or a public contract and has no safe default; an action outside the guardrails below. Then resume the chain where it stopped.
- **A specialist never asks.** It reports blockers under **Decision needed**.
- **Decisions go to `decision-maker`.** Collect every pending decision of the step (a specialist's **Decision needed**, an ambiguity in the spec, a choice between two valid implementations) and launch the `decision-maker` agent once with the need, the decisions, their options and the files already identified. Skip it when there is none. `Decide` verdicts are applied and recorded: in the `Decisions` section of the spec, or in the final report when there is no spec. `Escalate` verdicts are put to the user with `AskUserQuestion`, the recommended option first. Guardrails are never sent to it.
- **Specs are approved automatically.** The `spec` playbook leaves a spec at `draft`; the pipeline sets `ready` itself once the spec reviewers report no blocking item and no unresolved decision.
- **Bounded loops.** Verification and review fixes run at most 2 rounds each. If something still fails, stop before committing, keep the changes in the working tree and report the failing output.

## Guardrails (never relaxed)

- Never work on the base branch (`main`, `master`, the repository default): create a feature branch first.
- Push only the current feature branch, with `git push -u origin HEAD`. Never push the base branch, never force-push, never delete a remote branch, never skip hooks.
- Stage by explicit path. Changes that were in the working tree before the task started are not part of it: leave them untouched and unstaged, and mention them in the report.
- Never stage secrets (`.env*`, keys, credentials), build output or caches.
- Verification stays scoped to the changed files. Never run a full suite, a full lint or a project-wide type-check.
- Everything written is in English: code, docs, branch names, commits, pull request. No AI attribution anywhere (see the `conventional-commits` skill). No ticket identifiers in specs, wiki notes or branch names.

## Feature pipeline

1. **Preflight.** Read `AGENTS.md`. Run `git status --short` and note what is already modified. Find the base branch (`git rev-parse --abbrev-ref origin/HEAD` without the `origin/` prefix). If the current branch is the base or HEAD is detached, create `<type>/<slug>` with `git switch -c`: `<type>` is the Conventional Commits type of the change (`feat`, `fix`, `refactor`…), `<slug>` the lowercase-hyphenated name of the work. Stay on any other branch. Check once that a remote exists and that `gh auth status` succeeds: if not, run the chain up to the commits and say the push and the pull request were skipped, and why.
2. **Triage.** *Trivial* (one file, no behavior, contract or product question): skip the spec and go to step 4 with a single local TDD loop. *Small*: lean spec, no specialist unless a trigger applies. *Large or risky*: full `spec` playbook with its slicing and triggered reviewers.
3. **Spec.** Run the `spec` playbook, resolve its open questions under the autonomy policy, then set `status: ready`.
4. **Implement.** Run the `implement-spec` playbook (TDD, slices in parallel only when their files do not overlap). For a trivial change, do the TDD loop yourself. The spec ends at `done` only after step 5 passes.
5. **Verify, then review.** Run the `verify` playbook; fix what it reports (round 1 and 2). Run the `review-diff` playbook on the final diff; apply every **Blocking** finding, re-run `verify` on the touched files, and stop after 2 rounds.
6. **Commit.** Run the `commit` playbook: logical commits, targeted staging, the spec file committed with the change unless the project keeps specs untracked.
7. **Pull request.** Run the `pr` playbook with `--create` (it pushes the feature branch, then opens the pull request).
8. **Report.** Branch, commits, pull request URL, every decision taken with its justification and confidence, decisions escalated to the user, checks run and their result, skipped steps and why, residual risks.

## Bug pipeline

1. Preflight as above (type `fix`).
2. Run the `bug` playbook: root cause, smallest fix, a test that fails before and passes after, `code-reviewer` pass.
3. Run `verify` on the changed files (2 rounds at most), then `commit`, then `pr` with `--create`, then the report. No spec.

## UI work

For a change with a user interface, add the matching audit before step 6: `a11y` on the diff (with its fix option, so findings are fixed), plus `critique` or `keyboard-nav` when the change adds or reworks a flow. Apply their blocking findings inside the same 2-round budget. Skip them for projects without a user interface.
