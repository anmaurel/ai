# Playbook: migrate

> Plan a safe migration, refactor or API/schema change (steps, compatibility, rollback, verification gates) without editing files

Plan a safe migration for this change (free-text description, spec path, or "diff" for the current modified diff) — taken from the user's request.

1. If the request names nothing to migrate, ask the user with the question tool what to migrate (a description, a spec path or `diff`).
2. Launch `migration-planner` with the task tool, passing the change verbatim.
3. Relay the final report as is. If it lists items under **Decision needed**, ask them with the question tool (likely answer first, as the recommended option) and, when the answers change the plan, launch the agent again with the original change followed by the answers.
4. Edit nothing: to implement the plan, the user turns it into a spec with the `spec` playbook.
