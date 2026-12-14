# AGENTS.md

This repository holds reusable, stack-agnostic AI-assistant configurations. It is not an application: there is nothing to build or run.

## Layout

| Path                           | Role                                                                 |
| ------------------------------ | -------------------------------------------------------------------- |
| `claude/`                      | Claude Code configuration — **the single source of truth**           |
| `opencode/`                    | OpenCode configuration — **generated** from `claude/`, never edited by hand |
| `scripts/generate-opencode.py` | Generator for `opencode/`                                            |

## Mandatory workflow when changing a configuration

1. Make the change in `claude/` only (agents, commands, skills, `settings.json`, `AGENTS.md`, `docs/`, `install.sh`).
2. **Regenerate `opencode/` right away**: `python3 -I scripts/generate-opencode.py`.
3. Verify it is in sync: `python3 -I scripts/generate-opencode.py --check` must print `opencode/ is up to date`.
4. Commit `claude/` and `opencode/` **together**, in the same commit.

Rules:

- Never edit a file under `opencode/` directly: the next generation overwrites it. If an OpenCode output is wrong, fix `scripts/generate-opencode.py` (or the source in `claude/`) and regenerate.
- If a new Claude Code feature has no OpenCode equivalent, document the gap in the translation table of `README.md` instead of silently dropping it.
- When a change adds a new agent, command, skill or permission pattern, check the generated result for it (mode, `permission` block, task allow-list) before committing.
- Keep `README.md` in sync with the commands, agents and skills that exist.

## Commands, agents and skills

**A command holds the workflow and talks to the user; an agent is a narrow specialist that returns a report.** This is the layout of Anthropic's own plugins (`feature-dev`, `code-review`).

- **Commands** (`claude/.claude/commands/<name>.md`): frontmatter (`description`, optional `argument-hint`) then the whole workflow: input handling, rules, which specialists to launch and when, the writes, the report format. They run in the main session.
- **The command asks the user, never the agent.** A subagent cannot ask the user questions (`AskUserQuestion` is removed from every subagent, even when listed in `tools:`). The command asks with `AskUserQuestion` (at most 4 questions per round, likely answer first), including for missing input and for the "Decision needed" items a specialist reports.
- **Agents** (`claude/.claude/agents/<name>.md`): one narrow job (review, audit, plan, slice, implement one slice), a fixed `tools:` list, read-only unless the job is to write. An agent never asks the user: when blocked, it stops and reports the blocker under "Decision needed" (or at the top of its report).
- A command never delegates its whole workflow to a single agent. If a workflow is long, the command launches specialists for the exploration and the review and keeps the dialogue and the writes.
- **Skills** (`claude/.claude/skills/<name>/SKILL.md`): knowledge that two or more commands or agents share (a convention, a format, a checklist). Write it once in a skill instead of copying it. A skill holds knowledge, never a workflow with side effects. Name = directory name, lowercase kebab-case, never equal to a command name; `description` says what it holds and when to use it; `user-invocable: false`; keep `SKILL.md` under 500 lines and move details into supporting files.
- A command loads a skill with "Load the `<name>` skill". An agent preloads it with `skills: [<name>]` in its frontmatter (inline list: the generator does not parse multi-line YAML); preload only in an agent that always needs the whole skill, never in reviewers that run in batches, and put bulky reference material in a supporting file read on demand. The generator rejects a skill reference that points to no skill.
- Flags (`--fix`, `--create`…) are parsed by the command.
- `scripts/generate-opencode.py` rejects a command that declares `agent:`, `context:` or `interactive:`, and a command without `description`.

## Conventions

- Everything is written in English: docs, commit messages, comments.
- Commits follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/), e.g. `feat(claude): add a security-audit command`, `fix(opencode): quote task names in permission block`. Use the scope `claude`, `opencode` or `scripts` when a change targets one area.
- No AI attribution in commits or pull requests: no mention of Claude, Anthropic or any other model, no `Co-Authored-By:` trailer.
- Never push unless asked.
- Keep the configuration stack-agnostic: no framework, package manager, ticket prefix, internal URL or personal path in `claude/` or `opencode/`.
