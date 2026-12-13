---
description: Plan a safe migration, refactor or API/schema change (steps, compatibility, rollback, verification gates) without editing files
argument-hint: "<description | spec path | diff>"
---

Plan a safe migration for this change (free-text description, spec path, or "diff" for the current modified diff):

$ARGUMENTS

1. If the arguments are empty, ask the user with AskUserQuestion what to migrate (a description, a spec path or `diff`).
2. Launch `migration-planner` with the Agent tool, passing the change verbatim.
3. Relay the final report as is. If it lists items under **Decision needed**, ask them with AskUserQuestion (likely answer first, as the recommended option) and, when the answers change the plan, launch the agent again with the original change followed by the answers.
4. Edit nothing: to implement the plan, the user turns it into a spec with `/spec`.
