---
description: Audit keyboard navigation (tab order, visible focus, keyboard traps) and axe-core rules in a real headless browser
argument-hint: "<route | feature | diff>"
---

Run a real-browser keyboard navigation audit (headless Playwright + axe-core, installed globally on the machine, never as project dependencies) on this scope (route, feature name, or "diff" — empty = current diff):

$ARGUMENTS

1. Launch `keyboard-nav-auditor` with the Agent tool, passing the scope verbatim.
2. If its report opens with a blocker that only the user can lift (ambiguous route, no reachable authenticated session, undocumented dev-server command), ask the user with AskUserQuestion (likely answer first, as the recommended option), then launch the agent again with the original scope followed by the answer.
3. Relay the final report as is.
