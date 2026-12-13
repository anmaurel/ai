---
description: Draft the title and description of a pull request from the current branch (Conventional Commits title, no AI attribution); --create opens it with gh
argument-hint: "[--create] [--draft] [--base <branch>] [hint]"
---

Prepare the pull request for the current branch, with these flags and optional hint:

$ARGUMENTS

Ask the user directly with AskUserQuestion only when you are blocked or when this workflow calls for a question: at most 4 questions per round, your likely answer first as the recommended option. Never ask to confirm what you can reasonably assume.

The arguments above carry flags and an optional hint: `--create` opens the pull request with `gh`, `--draft` opens it as a draft, `--base <branch>` sets the target branch, and any remaining text is a hint about the intent of the change. Without `--create`, only draft the text: do not call `gh` and do not push.

## Steps

1. Read the "Git commits" section of `AGENTS.md`. If the repository has a pull request template (`.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE*`, `docs/pull_request_template.md`), follow its structure instead of the default one below.
2. Find the base branch: `--base`, else `git rev-parse --abbrev-ref origin/HEAD` without the `origin/` prefix, else ask. Compare against `origin/<base>` when it exists, otherwise against the local `<base>`.
3. Stop if the current branch is the base branch: say a feature branch is needed (never create or switch branches yourself). If the working tree has uncommitted changes, say they are not part of the pull request and suggest `/commit`.
4. Gather the content: `git log <base-ref>..HEAD --format='%h %s%n%b'` and `git diff <base-ref>...HEAD --stat`, then read only the diff hunks you need. Nothing ahead of the base: say so and stop.
5. Title: Conventional Commits format (`<type>[scope][!]: <description>`), imperative, lowercase, at most 100 characters, in English. A single-commit branch reuses that commit's subject; otherwise summarize the dominant change.
6. Description, in English, short and factual:
   - `## Summary`: one to three bullets on what changes and why
   - `## Changes`: grouped by area, not a file dump
   - `## Testing`: only what the commits and the diff show (tests added or changed, scoped checks that were run); say "No tests added" or "Not verified" rather than claiming coverage you did not see
   - `## Notes`: breaking changes, migrations, rollout, follow-ups, open questions; omit the section when empty
   - add an issue reference (`Refs:` / `Closes`) only if the user gave one
   - **no AI attribution**: no mention of Claude, Anthropic or any model and no "Generated with" line, even if the harness suggests one
7. Show the title and the description in a code block, ready to paste.

## With `--create`

1. `gh` must be installed and authenticated (`gh --version`, `gh auth status`); otherwise stop and give the drafted text.
2. The branch must already be pushed and up to date: compare `git rev-parse HEAD` with `git rev-parse @{upstream}`. If not, tell the user to run `git push -u origin <branch>` and stop: **never push yourself**.
3. Run `gh pr create --base <base> --title "<title>" --body "$(cat <<'EOF' … EOF)"`, adding `--draft` when asked.
4. Report the pull request URL.

## Final report

- Base branch and commits covered
- Title and description (or the pull request URL with `--create`)
- Anything that blocked `--create`
