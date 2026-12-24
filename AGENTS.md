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
5. **Push right away, without being asked**, when the current branch is `full-auto` (the main line of this repository): once the change is complete, regenerated and `--check` is green, commit and run `git push` for that branch. Do not wait for the user to say "commit and push".

Rules:

- Never edit a file under `opencode/` directly: the next generation overwrites it. If an OpenCode output is wrong, fix `scripts/generate-opencode.py` (or the source in `claude/`) and regenerate.
- If a new Claude Code feature has no OpenCode equivalent, document the gap in the translation table of `README.md` instead of silently dropping it.
- When a change adds a new agent, command, skill or permission pattern, check the generated result for it (mode, `permission` block, task allow-list) before committing.
- Keep `README.md` in sync with the commands, agents and skills that exist.

## Automatic workflow, agents and skills (branch `full-auto`)

This variant has **no slash commands**. The user states a goal in plain language; the main session runs the whole chain (worktree, spec, TDD, scoped verification, review, commits, squash, push to the base branch; no pull request) and asks only when blocked.

- **The entry point is `claude/.claude/rules/auto-workflow.md`**, not `AGENTS.md`: a project that already has its own `CLAUDE.md` or `AGENTS.md` keeps it untouched, and the rules file is still loaded. It tells the main session to load the `auto-workflow` skill on any request that builds, changes, fixes, reviews, audits, documents or plans something, and holds the git rules of the chain. `install.sh` merges `settings.json` permissions and appends `@AGENTS.md` to an existing `CLAUDE.md`; keep it additive (never remove a project's entry).
- **Skill `auto-workflow`** (`claude/.claude/skills/auto-workflow/`): `SKILL.md` holds the request routing, the autonomy policy, the guardrails and the feature and bug pipelines; `playbooks/<name>.md` holds one procedure each (the former commands), read only when their step starts. This is a deliberate exception to "a skill holds knowledge, never a workflow", because there is no command to hold the workflow.
- **Playbooks never ask by default**: they follow the autonomy policy of `SKILL.md` (decide with a documented assumption, ask with `AskUserQuestion` only when blocked: at most 4 questions per round, likely answer first). A playbook never declares frontmatter.
- **Agents** (`claude/.claude/agents/<name>.md`): one narrow job (review, audit, plan, slice, implement one slice), a fixed `tools:` list, read-only unless the job is to write. An agent never asks the user: when blocked, it stops and reports the blocker under "Decision needed" (or at the top of its report). The main session classifies it: safe default, or ask.
- A playbook launches specialists for exploration and review and keeps the dialogue and the writes; it never delegates its whole workflow to a single agent (a subagent cannot ask the user questions).
- **Other skills** (`claude/.claude/skills/<name>/SKILL.md`): knowledge that two or more playbooks or agents share (a convention, a format, a checklist). Name = directory name, lowercase kebab-case; `description` says what it holds and when to use it; `user-invocable: false`; keep `SKILL.md` under 500 lines and move details into supporting files. A playbook loads a skill with "Load the `<name>` skill"; an agent preloads it with `skills: [<name>]` (inline list), only when it always needs the whole skill.
- Git guardrails live in `settings.json`: the base branch may receive one fast-forward push (`git push origin HEAD:main` or `:master`), every force push, remote deletion and hook skip is denied. Keep the `auto-workflow` guardrails, the `commit` and `pr` playbooks and `claude/AGENTS.md` ("Git commits") consistent with it.
- `scripts/generate-opencode.py` accepts a configuration with no `claude/.claude/commands/` directory; a command file would still be validated and generated if one is added.

## Conventions

- Everything is written in English: docs, commit messages, comments.
- Commits follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/), e.g. `feat(claude): add a security-audit command`, `fix(opencode): quote task names in permission block`. Use the scope `claude`, `opencode` or `scripts` when a change targets one area.
- No AI attribution in commits or pull requests: no mention of Claude, Anthropic or any other model, no `Co-Authored-By:` trailer.
- Push automatically only the `full-auto` branch, after a complete and checked change (see step 5). Any other branch of this repository, `main` included, is pushed only when the user asks.
- Keep the configuration stack-agnostic: no framework, package manager, ticket prefix, internal URL or personal path in `claude/` or `opencode/`.
