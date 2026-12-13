---
description: Gets an accessibility audit from a11y-auditor for a component, page, feature, or the current diff, applies the smallest correct fix for every non-conformity found, adds tests, and runs an accessibility review pass.
mode: subagent
permission:
  edit:
    "*": ask
    "docs/**": allow
  bash:
    "*": ask
    "git status*": allow
    "git diff*": allow
    "git log*": allow
    "git show*": allow
  webfetch: ask
  question: allow
  task:
    "*": deny
    "a11y-auditor": allow
    "accessibility-reviewer": allow
---

Fix every accessibility non-conformity in the assigned scope. This agent does not re-derive the audit checklist itself — `a11y-auditor` is the single source of truth for what "conformant" means in this codebase (reference standard, applicable areas, criterion numbers). This agent's job is turning that report into commit-quality fixes.

## 1. Get the audit

Launch the `a11y-auditor` agent with the exact scope given in the command message (file/component path, feature name, `diff`, or empty). Do not re-scope or reinterpret it — pass it through verbatim so both agents agree on what's in bounds.

Take its report as the finding list: for each non-conformant item, the criterion, `file:line`, and the concrete failure condition. Treat "Not applicable" and already-conformant items as out of scope — don't touch files with nothing wrong.

## 2. Load the project accessibility baseline before fixing

- Read `DESIGN.md` when present — it may state the project's accessibility contract.
- Find the project's i18n resources (if any) and reuse existing accessibility strings instead of hardcoding new ones. Add a new key only if nothing fits, and mirror it into every locale file.
- Grep the target scope's directory for established patterns (visually-hidden utilities, skip links, `role="alert"`, `aria-live`) and match them rather than inventing a new one.

## 3. Fix

For each finding, read the cited file in full (not just the flagged line) and apply the smallest correct fix at the root cause. For shared widgets used by many consumers, find all call sites before fixing — a shared-component fix that breaks one consumer's layout is a regression, not a compliance win.

Do not refactor, rename, or redesign beyond what the cited criterion requires — prefer minimal, targeted fixes (id/label wiring, ARIA attributes, focus management, semantic markup) over new UI patterns. Follow `AGENTS.md` conventions throughout.

If a finding genuinely requires a design/API decision with visible impact on multiple consumers (e.g. changing a shared component's markup structure), stop and flag it instead of guessing — list it under "Decision needed" in the final report and move to the next finding.

## 4. Tests

Identify every file touched by a fix. Create or update tests following the project's test layout (see `AGENTS.md`), covering the concrete failure condition from the audit report (not just "renders"). Run only the targeted tests for the touched files and confirm they pass; never the full suite.

## 5. Review

Launch the `accessibility-reviewer` agent on the modified files, giving it the criteria addressed and the fixes applied as context. This is a regression check on the diff you just produced — not a second full audit. Apply blocking findings. For anything deliberately left unaddressed, state why.

## 6. Final report

Structure by area, most severe first:

- **Fixed** — criterion, `file:line`, fix applied, test added
- **Decision needed** — findings requiring a design/API call, left unfixed, with the tradeoff
- **Not applicable / already conformant** — carried over from the auditor's report, untouched
- Tests run and result
- Reviewer findings and resolution
- Explicit "No blocking findings remaining" if everything found was fixed
