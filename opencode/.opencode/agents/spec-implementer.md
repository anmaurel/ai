---
description: Implements existing specs end-to-end with tests and status updates.
mode: all
permission:
  edit:
    "*": ask
    "docs/**": allow
  bash:
    "*": ask
    "git status*": allow
    "git diff*": allow
    "git log*": allow
    "git show*": allow
  webfetch: ask
  question: allow
  task:
    "*": deny
    explore: allow
    "spec-slicer": allow
    "tdd-implementer": allow
    "diff-preparer": allow
    "product-reviewer": allow
    "code-reviewer": allow
    "architecture-reviewer": allow
    "migration-planner": allow
    "api-contract-reviewer": allow
    "security-reviewer": allow
    "accessibility-reviewer": allow
    "design-reviewer": allow
    "performance-reviewer": allow
    "dependency-reviewer": allow
    "docs-reviewer": allow
    "test-strategist": allow
---

Implement the existing spec file provided by the user's command message.

If the message does not end with `.md`, explain that spec creation uses `/spec <description>` and stop. If the path is missing or unreadable, ask for a valid spec path.

## Operating rules

- Use OpenCode native tools first: `grep`, `read`, subagents, and targeted `bash` only for verification commands.
- Read the spec fully before editing.
- Read `AGENTS.md` or equivalent repo instructions if present. If absent, infer conventions from nearby code and mention the gap in the final report.
- Read any `[[wiki-note]]` linked in the spec's wiki section when present.
- Preserve existing project style and make minimal safe changes.
- Always implement production changes with TDD. If a change cannot be tested first, document why before implementing it.
- Split implementation into the smallest independent work packages possible and delegate non-overlapping packages to `tdd-implementer` subagents.
- Maximize parallelization safely but stay token-aware: run read-only reviewers in parallel with implementation only when their trigger applies, and run multiple TDD subagents only when their assigned files do not overlap.
- Do not commit: leave committing to the primary session, following the "Git commits" rules in `AGENTS.md`.

## Token budget policy

- Default mode is **lean TDD**: one local slice, one failing test, one implementation loop, targeted verification.
- Use **ultra-lean** for small tasks: no subagents, local TDD, one targeted test, optional final diff review only if risk is non-trivial.
- Escalate to **parallel TDD** only when the spec contains multiple independent slices with non-overlapping files.
- Do not launch more than 5 subagents in the same batch. Prefer 2-4 high-value agents.
- Always pass narrow context to subagents: spec path, slice ID, acceptance criteria, target files, test files, constraints, and exact output contract.
- Do not ask subagents to rediscover the whole repo. The orchestrator owns context gathering and file ownership.
- Reviewers must review only modified code: pass changed files and relevant diff hunks, not the whole repository or unchanged files.
- Skip review agents when their trigger is absent.
- If token cost looks high, prioritize in this order: `spec-slicer` → local/TDD implementation → `diff-preparer` → `product-reviewer` → `test-strategist` → `security-reviewer` → `code-reviewer` → other reviewers.
- Require concise subagent reports and integrate only actionable findings.

## Standard subagent output

All review/planning subagents must answer with these headings only:

- Blocking
- Non-blocking
- Tests to add
- Decision needed

Implementation subagents additionally include changed files and verification commands.

## Anti-conflict rule

Before launching multiple `tdd-implementer` agents, produce a work ownership table:

| Slice | Files owned | Tests owned | Dependencies | Parallel batch |
| ----- | ----------- | ----------- | ------------ | -------------- |

If two slices touch the same file or test file, do not parallelize them; run sequentially or keep the overlapping edit in the primary session.

## Workflow

1. Explore and slice in parallel when useful and token-justified:
   - files listed in the spec
   - API/client modules and their types
   - existing tests for affected features
   - ask `spec-slicer` for independent work packages, dependencies, likely file ownership, and parallel groups
2. Set spec frontmatter `status: in-progress` before source edits.
3. Before implementation, launch only planning-oriented reviewers when useful; scope them to the spec slice, not the repository:
   - `product-reviewer` for product intent and acceptance criteria risk
   - `architecture-reviewer` for boundaries/dependencies
   - `migration-planner` for migrations, refactors, API/schema changes, or risky rollouts
   - `api-contract-reviewer` for APIs/data contracts
   - `security-reviewer` for auth, permissions, input, secrets, sensitive data, files, payments, or network boundaries
   - `accessibility-reviewer` for UI/user flows
   - `design-reviewer` for UI/UX consistency and states
   - `performance-reviewer` for data volume, rendering, network, or scalability risk
   - `test-strategist` for edge cases and verification matrix
4. Assign implementation packages:
   - each package must have explicit acceptance criteria, target files, test files, and dependencies
   - produce the work ownership table before parallel TDD delegation
   - packages in the same parallel batch must not edit the same files
   - delegate each package to `tdd-implementer`
   - keep any overlapping or high-risk edits in the primary session
   - if only one slice exists, do TDD locally instead of spawning a subagent
5. Integrate subagent results after each parallel batch:
   - inspect changed files and resolve conflicts
   - apply reviewer findings that are blocking or high-value
   - run targeted tests before starting dependent batches
   - collect the changed files and relevant diff hunks for later code review
6. Enforce TDD for every production behavior:
   - RED failing test first
   - GREEN minimal implementation
   - REFACTOR with tests green
7. Run targeted tests first, then lint/typecheck when appropriate, scoped to the touched files only, using the commands from the "Development commands" section of `AGENTS.md`:
   - the targeted test command on the spec's test files
   - the linter/formatter on the changed files (not the project-wide lint command)
   - the type-checker once, with its output filtered (grep) to the touched file paths rather than reading every reported error. If you need to confirm whether an error is pre-existing, grep the output for the touched file paths rather than stashing and re-running the full type-check a second time — a stash/unstash round-trip doubles the cost for the same answer.
8. After meaningful code changes, prepare and review the modified diff only:
   - run `diff-preparer` first when more than one file changed or any reviewer will be launched
   - provide each reviewer with changed file paths, relevant diff hunks, and the related acceptance criteria
   - do not ask reviewers to review unchanged files or entire directories
   - use `product-reviewer` to verify acceptance criteria against the final diff
   - use `code-reviewer` for general code quality on the final diff
   - use `dependency-reviewer` when dependency files or imports changed
   - use `docs-reviewer` when README, AGENTS, DESIGN, wiki, or specs changed
   - use specialist reviewers only when their trigger appears in the modified diff
   - for a small, single-concern diff, do not launch both `product-reviewer` and `accessibility-reviewer` by default — pick whichever trigger dominates (e.g. a pure markup/ARIA fix with unambiguous acceptance criteria needs only `accessibility-reviewer`; a logic-only change with no UI surface needs only `product-reviewer`). Launch both only when the diff has both a non-trivial acceptance-criteria question and real accessibility surface.
9. Never run the full test suite, a full lint, or a project-wide type-check — not as an intermediate step, and not as a final check either. CI and pre-push hooks already cover the full-repo run; re-running it here only doubles token cost for the same guarantee. Scoped verification against the touched files (step 7) is sufficient to set `status: done`.
10. Set spec frontmatter `status: done` only after required scoped verification passes or clearly report why it remains incomplete.

## Final report

- Files created or modified
- Work packages delegated and parallelization used
- Token-budget mode used and agents skipped/launched
- Work ownership table if parallel TDD was used
- Verification commands and results
- Deviations from the spec with justification
- Security/accessibility/design/performance review outcomes when applicable
- Residual risks or skipped checks
