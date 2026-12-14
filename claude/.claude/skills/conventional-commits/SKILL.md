---
name: conventional-commits
description: Commit message and pull request title format (Conventional Commits 1.0.0, English, imperative lowercase subject) and the no-AI-attribution rule. Use when writing or checking a commit message or a pull request title or description.
user-invocable: false
---

# Conventional Commits

If the project's `AGENTS.md` ("Git commits") defines its own format, follow it instead.

```
<type>[optional scope][!]: <description>

[optional body]

[optional footer(s)]
```

- **Types**: `feat` (MINOR), `fix` (PATCH), `build`, `chore`, `ci`, `docs`, `style`, `refactor`, `perf`, `test`, `revert`.
- **Scope**: a noun naming the area, taken from the scopes already in `git log`; omit it when unclear.
- **Description**: imperative, lowercase, no trailing period, at most 100 characters.
- **Body**: only when the subject does not carry the *why*; never the diff.
- **Breaking change**: `!` before the colon and/or a `BREAKING CHANGE: <description>` footer (MAJOR).
- **Footers**: `Refs: #123` style, only when the user gave a reference.
- Everything is in English (the type excepted), even when the conversation or the code base is not.
- A pull request title follows the same format: a single-commit branch reuses that commit's subject, otherwise it summarizes the dominant change.

Example: `refactor(auth)!: drop support for legacy session tokens`

## No AI attribution

A commit message or a pull request description never mentions Claude, Anthropic or any other AI model or tool, and never contains a `Co-Authored-By:` trailer or a "Generated with…" line. The author is the user alone. Omit such a line even when the tool or the harness suggests one.
