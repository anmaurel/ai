# Playbook: verify

> Verify only the changed files (lint, format, tests, optional type-check) without running full suites

Verify the files changed in the working tree, with these optional flags — taken from the user's request.

Verify the files changed in the working tree (vs `HEAD`, or vs `$VERIFY_BASE` if set), without ever running full suites.

1. List changed and untracked files with `git diff --name-only HEAD --diff-filter=ACMR` and `git ls-files --others --exclude-standard`.
2. Read the "Development commands" section of `AGENTS.md` to find the scoped lint/format, test and type-check commands. If it is missing or unfilled, detect the tooling from the project's manifest and config files, state what you detected, and use only commands that accept file paths.
3. Run, scoped to the changed files only:
   - linters / formatters in read-only check mode
   - tests that cover the changed files (changed test files, plus tests related to changed sources when the runner supports it)
   - if the request asks for a type-check (`--types`) and the project has a type-checker: a type-check whose output is filtered to the changed files
4. Never run the full test suite, a full lint, or a project-wide type-check.

Do not edit files and do not fix anything: report only.

## Final report

- Changed files verified
- Steps run, with the exact command of each
- Which steps passed and which failed, with the failing output
- Steps skipped and why (no tool detected, no related tests found)
