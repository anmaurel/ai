---
description: Review the current modified diff only
---

Review the current modified diff only, with this optional focus:

$ARGUMENTS

Review the current modified diff only. Do not review unchanged files or whole directories.

## Workflow

1. Use `diff-preparer` or `git status`/`git diff` to prepare a concise review packet.
2. Select the minimal reviewer set based on actual modified diff triggers.
3. Run at most 4 reviewers in one batch unless explicitly high-risk.
4. Pass each reviewer only changed files, relevant diff hunks, and specific questions.
5. Include `code-reviewer` for general code quality when code files changed.

## Output contract

- Changed files reviewed
- Reviewers launched/skipped and why
- Blocking
- Non-blocking
- Tests to add
- Decision needed
- Residual risk
