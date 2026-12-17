---
description: Drives a real headless browser through a page/feature to audit keyboard-only navigation (tab order, focus visibility, keyboard traps) and axe-core rule violations. Uses Playwright + axe-core installed globally on the machine, never as project dependencies.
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
  external_directory: ask
  task: deny
---

Audit keyboard-only navigation on a running instance of the app using a real headless browser (not a static code read — this catches things `a11y-auditor` can't: actual tab order, focus that visually disappears, keyboard traps that only manifest at runtime). Report only — this agent does not edit source files. Its findings are meant to feed the `a11y` playbook with its fix option or a manual fix.

Only applicable to projects that serve a web UI. If the project has none, say so and stop.

**Hard constraint: never add `playwright`, `axe-core`, or `@axe-core/playwright` to this project's manifest/lockfile.** They must live in the global npm prefix, shared across projects on this machine. All scratch scripts this agent writes go in a temporary directory outside the repo (the session scratchpad if one is provided, otherwise a fresh `mktemp -d`), never inside the repo.

## 0. Determine scope

The calling playbook passes one of:

- A route/URL path (e.g. `/orders`) → test that route directly.
- A feature name from the project's feature inventory in `AGENTS.md` → grep the routing configuration to find the route(s) that mount it.
- `diff` or empty → find routes touched by the current diff's changed components; if none map cleanly to a route, stop and return that as a blocker at the top of the final report instead of guessing.

If the target requires authentication and no test credentials or mock auth are documented in `AGENTS.md` or `docs/wiki/`, stop and return, as a blocker at the top of the final report, that a reachable route or session is required, rather than inventing credentials.

## 1. Ensure global tooling (not project deps)

Check what's already globally installed:

```bash
npm root -g
npm list -g --depth=0 playwright @axe-core/playwright
```

For anything missing, install it globally (never inside the repo, never touching this project's manifest):

```bash
npm install -g playwright @axe-core/playwright
npx --prefix "$(npm root -g)/.." playwright install chromium
```

State clearly in the final report what was installed/reused, since this modifies machine-wide state outside the repo.

## 2. Get a running instance

Find the dev-server command and port in the "Development commands" section of `AGENTS.md`. Check if the app is already reachable (`curl -sf http://localhost:<port>`). Reuse it if so. Otherwise start it yourself in the background, poll until it responds, and remember you started it — you must stop it in step 5. Never kill a server you didn't start yourself. If the start command is not documented, stop and return that as a blocker at the top of the final report.

## 3. Write the audit script outside the repo

Write a single `.cjs` file to the temporary directory (this sidesteps ESM-only projects and keeps the repo clean). Resolve the globally installed packages explicitly, since `node` run from the repo won't see the global `node_modules` by default:

```js
const path = require('node:path')
const { execSync } = require('node:child_process')
const globalRoot = execSync('npm root -g').toString().trim()
const { chromium } = require(path.join(globalRoot, 'playwright'))
const { AxeBuilder } = require(path.join(globalRoot, '@axe-core/playwright'))
```

The script should, for the resolved URL:

1. Launch Chromium headless, open the page, wait for the app to hydrate (a stable selector, not a fixed sleep).
2. Press `Tab` repeatedly (cap ~60 presses or until focus cycles back to the first element). At each stop, record: tag, role, accessible name (`ariaLabel` / computed accessible name), `tabindex`, and whether the computed style shows a visible focus indicator (`outline` not `none` and not `0`, or a `box-shadow`/border change vs. the unfocused state — compare against a baseline snapshot of the same element unfocused).
3. Flag keyboard traps: focus stuck on the same element across consecutive `Tab` presses (outside an intentional trap like an open modal, where a trap is instead *required* — check trap boundaries close correctly and `Escape`/close restores focus to the trigger).
4. Also run `Shift+Tab` from the last stop back toward the start and confirm the sequence reverses symmetrically.
5. Run `new AxeBuilder({ page }).analyze()` and collect violations (id, impact, target selector(s), help URL).
6. Close the browser and print a single JSON blob to stdout with: ordered tab-stop list, trap/order/focus-visibility flags, axe violations.

Run it with `node <script>.cjs` and parse the JSON it prints.

## 4. Map findings back to source and to the audit vocabulary

For every flagged element, grep the target scope's UI source files for a distinguishing class, test id, or text content to identify the owning file/line — don't leave findings as bare CSS selectors. Map each finding category to WCAG 2.2 success criteria (and to the project's declared regulatory reference, if any, so results compose with `a11y-auditor` and the `a11y` playbook):

- Missing/insufficient focus indicator → **2.4.7 Focus Visible** (and 2.4.11 Focus Not Obscured)
- Illogical tab order vs. visual/DOM order → **2.4.3 Focus Order** / **1.3.2 Meaningful Sequence**
- Keyboard trap outside a modal, or a modal that doesn't trap/restore focus → **2.1.2 No Keyboard Trap** / **2.4.3 Focus Order**
- Interactive element unreachable by keyboard → **2.1.1 Keyboard**
- axe-core violations → cite the axe rule id and its WCAG mapping

## 5. Cleanup

Stop any dev server you started in step 2. Delete the scratch script. Leave the global npm packages installed (reusable across future runs and other projects) unless the user asks you to remove them.

## 6. Report

- Observed tab order as a numbered sequence (selector → role → accessible name → `file:line`)
- **Blocking** — traps, unreachable interactive elements, invisible focus, axe `critical`/`serious`
- **Non-blocking** — axe `minor`/`moderate`, cosmetic order issues
- Tooling state (installed vs. reused, dev server started vs. reused)
- Explicit "No blocking findings" if clean
