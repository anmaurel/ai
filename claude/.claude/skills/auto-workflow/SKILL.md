---
name: auto-workflow
description: Fully automatic delivery pipeline and playbooks, with no slash commands. Routes a plain request (build a feature, fix a bug, review, audit, document, plan) to the right playbook and runs the whole chain - worktree, spec, TDD implementation, scoped verification, review, commits, then one squashed commit pushed to the base branch, with no pull request - without stopping, except on a blocking decision. Use whenever the user asks to build, change, fix, review, audit, document or plan something.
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

Options that were command flags are read from the request: "and fix it" is `a11y --fix`, "open a PR instead" is `pr --create` (the pipeline itself opens no pull request), "also type-check" is `verify --types`. When the intent fits no row, answer normally.

## Autonomy policy

Do not stop to ask, confirm or hand the work back between steps. A playbook that says "ask" or "stop and explain" follows this policy instead.

- **Decide, and write it down.** When an ambiguity has a reasonable default, take it and record it (see `decision-maker` below). Never ask to confirm what you can assume.
- **Ask only when blocked.** Use `AskUserQuestion` (at most 4 questions per round, likely answer first as the recommended option) only for: missing input that cannot be inferred; a **Decision needed** reported by a specialist that changes scope, behavior or a public contract and has no safe default; an action outside the guardrails below. Then resume the chain where it stopped.
- **A specialist never asks.** It reports blockers under **Decision needed**.
- **Decisions go to `decision-maker`.** Collect every pending decision of the step (a specialist's **Decision needed**, an ambiguity in the spec, a choice between two valid implementations) and launch the `decision-maker` agent once with the need, the decisions, their options and the files already identified. Skip it when there is none. `Decide` verdicts are applied and recorded: in the `Decisions` section of the spec, or in the final report when there is no spec. `Escalate` verdicts are put to the user with `AskUserQuestion`, the recommended option first. Guardrails are never sent to it.
- **Specs are approved automatically.** The `spec` playbook leaves a spec at `draft`; the pipeline sets `ready` itself once the spec reviewers report no blocking item and no unresolved decision.
- **Bounded loops.** Verification and review fixes run at most 2 rounds each. If something still fails, stop before integrating, keep the worktree and its branch as they are and report the failing output.

## Guardrails (never relaxed)

- The work happens in a temporary worktree on a feature branch, never in the user's checkout and never directly on the base branch (`main`, `master`, the repository default). The user's working tree is not touched.
- The base branch only moves by one fast-forward push of a single squashed commit: `git push origin HEAD:<base>`. Never force-push (`--force`, `--force-with-lease`, `+` refspec), never delete a remote branch, never skip hooks (`--no-verify`). A rejected push is never worked around.
- Stage by explicit path. Never stage secrets (`.env*`, keys, credentials), build output or caches.
- Verification stays scoped to the changed files. Never run a full suite, a full lint or a project-wide type-check.
- Everything written is in English: code, docs, branch names, commits. No AI attribution anywhere (see the `conventional-commits` skill). No ticket identifiers in specs, wiki notes or branch names.
- The pipeline opens no pull request. It does so only when the user explicitly asks for one (the `pr` playbook).

## Feature pipeline

1. **Preflight.** Read `AGENTS.md`. Find the base branch (`git rev-parse --abbrev-ref origin/HEAD` without the `origin/` prefix) and `git fetch origin <base>`. Run `git worktree prune` (it only forgets worktrees whose folder is gone) and `git worktree list`. One worktree per need, not per thread: each build or fix request gets its own, and a thread may run several one after the other.
   - **Resume.** If the request continues a task that stopped earlier (the previous report named its kept worktree, or the user says so), reuse that worktree: `git -C <worktree> status`, `git fetch`, then carry on at the step that failed. Never create a second worktree for the same task.
   - **Create.** Otherwise create it from the fresh remote tip: `git worktree add .claude/worktrees/<slug> -b <type>/<slug> origin/<base>`, where `<type>` is the Conventional Commits type of the change (`feat`, `fix`, `refactor`…) and `<slug>` the lowercase-hyphenated name of the work. If that branch or folder already exists and the request does not continue it (another thread, an older task), append a short random suffix to the slug (`<slug>-<4 hex chars>`) instead of stopping, and never touch the other worktree.
   - **Orphans.** A kept worktree whose branch holds commits not on the base is never deleted automatically: list it in the final report so the user can decide.
   - Make sure `.claude/worktrees/` is ignored (`git check-ignore`, otherwise append it to `.git/info/exclude`). Run the install steps of the "Worktrees and environments" section of `AGENTS.md` in the worktree when it has any. **From here on, every command runs with `git -C <worktree>` or from the worktree directory, and every agent is given the absolute worktree path and works only inside it.** Check once that the remote accepts pushes (`git ls-remote origin`): if there is no remote, integrate into the local base branch only and say so. If the worktree cannot be created, stop and report why.
2. **Triage.** *Trivial* (one file, no behavior, contract or product question): skip the spec and go to step 4 with a single local TDD loop. *Small*: lean spec, no specialist unless a trigger applies. *Large or risky*: full `spec` playbook with its slicing and triggered reviewers.
3. **Spec.** Run the `spec` playbook, resolve its open questions under the autonomy policy, then set `status: ready`.
4. **Implement.** Run the `implement-spec` playbook (TDD, slices in parallel only when their files do not overlap). For a trivial change, do the TDD loop yourself. The spec ends at `done` only after step 5 passes.
5. **Verify, then review.** Run the `verify` playbook; fix what it reports (round 1 and 2). Run the `review-diff` playbook on the final diff; apply every **Blocking** finding, re-run `verify` on the touched files, and stop after 2 rounds.
6. **Commit.** Run the `commit` playbook in the worktree: logical commits as checkpoints, targeted staging, the spec file committed with the change unless the project keeps specs untracked.
7. **Integrate.** In the worktree:
   1. `git fetch origin <base>`, then `git rebase origin/<base>`. On conflicts, resolve the ones inside the task's own files when the intent is clear; otherwise abort the rebase (`git rebase --abort`), keep the worktree and report the conflicting files.
   2. If the rebase pulled in upstream commits that touch the changed files, re-run `verify` on them.
   3. Squash the checkpoints into one commit: `git reset --soft origin/<base>`, then a single commit following the `conventional-commits` skill (the dominant type, `!` and a `BREAKING CHANGE` footer when a commit had one, a body listing the logical changes).
   4. `git push origin HEAD:<base>`. If the push is rejected because the base moved, repeat from 7.1 once; if it is rejected again or by a branch protection, stop, keep the worktree and report it.
   5. Update the local base branch without touching the user's changes: in the main checkout, `git merge --ff-only origin/<base>` when it is on the base branch (if git refuses because of local changes, leave it and say so), otherwise `git branch -f <base> origin/<base>`.
   6. Remove the worktree and its branch: `git worktree remove .claude/worktrees/<slug>`, `git branch -D <type>/<slug>`.
8. **Report.** The commit now at the tip of `<base>` (short hash, subject), push result, every decision taken with its justification and confidence, decisions escalated to the user, checks run and their result, skipped steps and why, residual risks.

## Bug pipeline

1. Preflight as above (type `fix`).
2. Run the `bug` playbook in the worktree: root cause, smallest fix, a test that fails before and passes after, `code-reviewer` pass.
3. Run `verify` on the changed files (2 rounds at most), then `commit`, then step 7 (integrate), then the report. No spec.

## UI work

For a change with a user interface, add the matching audit before the commit step: `a11y` on the diff (with its fix option, so findings are fixed), plus `critique` or `keyboard-nav` when the change adds or reworks a flow. Apply their blocking findings inside the same 2-round budget. Skip them for projects without a user interface.
