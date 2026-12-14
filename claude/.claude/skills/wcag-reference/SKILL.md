---
name: wcag-reference
description: Accessibility audit rules - how to pick the reference standard (WCAG 2.2 AA, or the project's regulatory reference), how to cite a finding, severity rules. The per-area checklist is in references/checklist.md. Use when UI code is audited or fixed for accessibility.
user-invocable: false
---

# WCAG reference

## Reference standard

Default: **WCAG 2.2 level AA**. If `AGENTS.md`, `PRODUCT.md` or `DESIGN.md` declares a regulatory reference (RGAA 4.x, EN 301 549, Section 508, AODA…), assess against it and cite its criterion numbers alongside the WCAG ones. State the reference at the top of the report. A project with no user interface has nothing to assess: say so and stop.

## Checklist

The per-area checklist is in `.claude/skills/wcag-reference/references/checklist.md`. Read it for a full audit; mark an area that does not apply "Not applicable" instead of skipping it.

## Citing a finding

Give the criterion (number and short label, plus the WCAG mapping when the reference is not WCAG), `file:line`, the concrete fix and the exact input or state that triggers the failure. Before flagging a regression risk on a shared component, read the actual consumer files. When a framework-behavior claim is central to a finding (e.g. attribute fallthrough), say how to verify it instead of asserting it.

## Severity

- **Blocking**: prevents keyboard or screen-reader use, or breaks a legal obligation at level A or AA.
- **Non-blocking**: AAA, comfort, cosmetic.
- **Decision needed**: the fix needs an API or design choice with visual impact or several consumers.

Prefer the smallest fix that satisfies the criterion (id and label wiring, ARIA attributes, focus management, semantic markup) over a new UI pattern or a redesign.
