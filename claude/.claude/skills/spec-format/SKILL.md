---
name: spec-format
description: Rules for specs in docs/specs - template, naming, status lifecycle, testable acceptance criteria, slices with dependencies and parallel groups, file-ownership table, specialist report headings. Use when writing, slicing, implementing or reviewing a spec.
user-invocable: false
---

# Spec format

Specs are ephemeral task-level documents that drive implementation; the wiki is the permanent knowledge. If the project's `AGENTS.md` defines a different rule, the project wins.

## File

- Start from `docs/specs/_template.md` and fill every section. One file per feature or slice, `docs/specs/<slug>.md`, lowercase-hyphenated; split a request with several independent features into several specs.
- English. **No personal names and no ticket identifiers** anywhere (slug, title, body, tags, metadata). Link wiki notes as `[[filename]]`, only the relevant ones.
- Status: `draft` → `ready` → `in-progress` → `done`. A generated spec is `draft`; `ready` is set by a human, or by the `auto-workflow` pipeline once the spec reviewers report nothing blocking and no unresolved decision. An implementation sets `in-progress` before the first source edit and `done` only once the scoped verification passes.

## Acceptance criteria

Each criterion is a checkbox, observable and testable: one behavior, one condition, one visible outcome. Cover the happy path, the empty and error states and the permission case when they apply.

- Bad: `The export works well`
- Good: `Given 120 orders, when the user selects "Export", a CSV with the header and 120 data rows is downloaded`

## Decisions

The `Decisions` section of a spec lists the choices settled during an automatic run: the decision, the choice, the evidence and the confidence. It is empty in a spec nobody has run yet.

## Technical contract

Real endpoints, types and file paths when found in the code, otherwise marked as assumptions; concrete test files; constraints taken from the wiki notes that were read.

## Slices

A slice is the smallest part that can be implemented and verified alone.

| ID  | Scope | Depends on | Parallel group | Suggested agent(s) | Likely files |
| --- | ----- | ---------- | -------------- | ------------------ | ------------ |

Slices of one parallel group never edit the same file, tests included. Sequential blockers come first. Before launching several `tdd-implementer` agents, produce an ownership table (`Slice | Files owned | Tests owned | Dependencies | Parallel batch`); two slices that touch the same file run sequentially or stay in the main session.

## Specialist report headings

A review or planning specialist answers with these headings only: **Blocking**, **Non-blocking**, **Tests to add**, **Decision needed**. An implementation specialist adds the changed files and the verification commands it ran. It never restates the spec.
