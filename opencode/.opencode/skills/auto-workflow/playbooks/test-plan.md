# Playbook: test-plan

> Design the test strategy and edge cases for a spec slice, a file or the current diff, without editing files

Design the test strategy for this scope (spec path with an optional slice id, file or feature path, or "diff" — empty = current diff) — taken from the user's request.

1. Launch `test-strategist` with the task tool, passing the scope verbatim.
2. Relay the final report as is. If it lists items under **Decision needed**, ask them with the question tool (likely answer first, as the recommended option) and, when the answers change the strategy, launch the agent again with the original scope followed by the answers.
3. Edit nothing: tests are written during implementation (the `implement-spec` playbook, the `bug` playbook).
