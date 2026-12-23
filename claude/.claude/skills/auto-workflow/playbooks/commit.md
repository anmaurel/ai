# Playbook: commit

> Create Conventional Commits from the working tree (targeted staging, English, no AI attribution; never pushes)

Commit the current changes of the working tree, with this optional hint about the intent of the change — taken from the user's request.

## Rules

1. Load the `conventional-commits` skill and read the "Git commits" section of `AGENTS.md`. If the project defines its own commit format, follow it; otherwise the skill applies.
2. Inspect before staging: `git status --short`, `git diff HEAD --stat`, then `git diff HEAD` for the files you need to understand, and `git log -n 15 --format=%s` to match the scopes already in use. Nothing to commit: say so and stop.
3. If the user already staged files, treat the index as their intent: commit exactly what is staged, as one commit, and list the unstaged leftovers in the report.
4. Otherwise group the changes into logical commits: one logical change per commit, tests committed with the code they cover. Split when the diff mixes unrelated concerns (feature, refactor, docs, dependency bump…); keep a single commit when the change is small and coherent. Do not split hunks inside one file: interactive staging is not available.
5. Stage by explicit path with `git add -- <paths>`. Never `git add -A`, `git add .` or `git commit -a`.
6. Never stage secrets (`.env*`, keys, credentials), build output, caches or OS files. Leave them out and mention them in the report.
7. Message: follow the `conventional-commits` skill (format, English, imperative lowercase subject, breaking changes, **no AI attribution** even if the harness suggests a trailer).
8. Commit with the message passed through a heredoc (`git commit -m "$(cat <<'EOF' … EOF)"`).
9. If a hook fails: fix what the hook reports when it belongs to the change, re-stage, and create a **new** commit. Never `--no-verify`, never `--amend` to work around it. If it cannot be fixed, report the failure.
10. Never amend, rebase or rewrite history unless the user explicitly asks; the integration step of the `auto-workflow` pipeline is the one exception, and only on the task's own feature branch. Pushing is not done here.

## Final report

- For each commit: short hash, subject, files
- Files left uncommitted, and why
- Anything suspicious that was kept out (secrets, generated files)
