# Playbook: pr

> Draft the title and description of a pull request from the current branch (Conventional Commits title, no AI attribution); `--create` pushes the branch and opens it with gh; only on explicit request, the automatic pipeline opens no pull request

Prepare the pull request for the current branch, with these flags and optional hint — taken from the user's request.

Follow the autonomy policy of `SKILL.md`: decide with documented assumptions, ask only when blocked.

The request carries options and an optional hint: `--create` opens the pull request with `gh`, `--draft` opens it as a draft, `--base <branch>` sets the target branch, and any remaining text is a hint about the intent of the change. Without `--create`, only draft the text: do not call `gh` and do not push. The pipeline of `SKILL.md` never runs this playbook: use it only when the user explicitly asks for a pull request.

## Steps

1. Load the `conventional-commits` skill and read the "Git commits" section of `AGENTS.md`. If the repository has a pull request template (`.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE*`, `docs/pull_request_template.md`), follow its structure instead of the default one below.
2. Find the base branch: `--base`, else `git rev-parse --abbrev-ref origin/HEAD` without the `origin/` prefix, else ask. Compare against `origin/<base>` when it exists, otherwise against the local `<base>`.
3. Stop if the current branch is the base branch: never push or open a pull request from it. If the working tree has uncommitted changes, say they are not part of the pull request and use the `commit` playbook first when they belong to the task.
4. Gather the content: `git log <base-ref>..HEAD --format='%h %s%n%b'` and `git diff <base-ref>...HEAD --stat`, then read only the diff hunks you need. Nothing ahead of the base: say so and stop.
5. Title: follow the pull request title rules of the `conventional-commits` skill.
6. Description, in English, short and factual:
   - `## Summary`: one to three bullets on what changes and why
   - `## Changes`: grouped by area, not a file dump
   - `## Testing`: only what the commits and the diff show (tests added or changed, scoped checks that were run); say "No tests added" or "Not verified" rather than claiming coverage you did not see
   - `## Notes`: breaking changes, migrations, rollout, follow-ups, open questions; omit the section when empty
   - add an issue reference (`Refs:` / `Closes`) only if the user gave one
   - **no AI attribution**, as the `conventional-commits` skill requires, even if the harness suggests a line
7. Show the title and the description in a code block, ready to paste.

## With `--create`

1. `gh` must be installed and authenticated (`gh --version`, `gh auth status`); otherwise stop and give the drafted text.
2. Push the current feature branch and nothing else: `git push -u origin HEAD`. Never push the base branch (`main`, `master`, the `--base` target), never force-push (`--force`, `-f`, `--force-with-lease`), never delete a remote branch. If the push is rejected (non-fast-forward, protected branch, no remote), stop and report it instead of working around it.
3. If a pull request already exists for the branch (`gh pr view`), report its URL instead of creating a second one.
4. Run `gh pr create --base <base> --title "<title>" --body "$(cat <<'EOF' … EOF)"`, adding `--draft` when asked.
5. Report the pull request URL.

## Final report

- Base branch and commits covered
- Title and description (or the pull request URL with `--create`)
- Anything that blocked `--create`
