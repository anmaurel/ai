# AGENTS.md

This repository holds reusable, stack-agnostic AI-assistant configurations. It is not an application: there is nothing to build or run.

## Layout

| Path                           | Role                                                                 |
| ------------------------------ | -------------------------------------------------------------------- |
| `claude/`                      | Claude Code configuration — **the single source of truth**           |
| `opencode/`                    | OpenCode configuration — **generated** from `claude/`, never edited by hand |
| `scripts/generate-opencode.py` | Generator for `opencode/`                                            |

## Mandatory workflow when changing a configuration

1. Make the change in `claude/` only (agents, commands, `settings.json`, `AGENTS.md`, `docs/`, `install.sh`).
2. **Regenerate `opencode/` right away**: `python3 -I scripts/generate-opencode.py`.
3. Verify it is in sync: `python3 -I scripts/generate-opencode.py --check` must print `opencode/ is up to date`.
4. Commit `claude/` and `opencode/` **together**, in the same commit.

Rules:

- Never edit a file under `opencode/` directly: the next generation overwrites it. If an OpenCode output is wrong, fix `scripts/generate-opencode.py` (or the source in `claude/`) and regenerate.
- If a new Claude Code feature has no OpenCode equivalent, document the gap in the translation table of `README.md` instead of silently dropping it.
- When a change adds a new agent, command or permission pattern, check the generated result for it (mode, `permission` block, task allow-list) before committing.
- Keep `README.md` in sync with the commands and agents that exist.

## Conventions

- Everything is written in English: docs, commit messages, comments.
- Commits follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/), e.g. `feat(claude): add a security-audit command`, `fix(opencode): quote task names in permission block`. Use the scope `claude`, `opencode` or `scripts` when a change targets one area.
- No AI attribution in commits or pull requests: no mention of Claude, Anthropic or any other model, no `Co-Authored-By:` trailer.
- Never push unless asked.
- Keep the configuration stack-agnostic: no framework, package manager, ticket prefix, internal URL or personal path in `claude/` or `opencode/`.
