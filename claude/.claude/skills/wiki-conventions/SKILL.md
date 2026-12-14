---
name: wiki-conventions
description: Rules for notes in docs/wiki - no personal names or ticket references, wikilinks, naming, folder and template per type, frontmatter, ADRs, index, pre-delivery checklist. Use when reading, writing, linting or linking wiki notes.
user-invocable: false
---

# Wiki conventions

`docs/wiki/` is the permanent project knowledge base. If the project's `AGENTS.md` defines a different rule, the project wins.

## Mandatory rules

- **No personal names** (developers, product owners, analysts, authors) and **no ticket or issue-tracker references**: not in content, tags, metadata, citations or file names. Keep a useful technical citation, rephrased without its author or ticket.
- Internal links are `[[filename]]` wikilinks (no extension, no path), never relative Markdown paths. A note name is unique across all folders.
- File names: lowercase words separated by hyphens. Language: English.

## Layout and templates

| Note type                       | Path                                      | Template (`docs/wiki/Templates/`) | `type`         |
| ------------------------------- | ----------------------------------------- | --------------------------------- | -------------- |
| External or internal API        | `docs/wiki/api/<api-name>.md`             | `api-note.md`                     | `api`          |
| Feature / functional spec       | `docs/wiki/features/<feature-name>.md`    | `feature-note.md`                 | `feature`      |
| Architecture decision / pattern | `docs/wiki/architecture/<subject>.md`     | `architecture-note.md`            | `architecture` |
| ADR                             | `docs/wiki/decisions/adr-<NNN>-<slug>.md` | `decision-note.md`                | `decision`     |

- Read the template before writing and fill every section (`N/A` or `To document` when information is missing). Never edit `Templates/`.
- A concept that deserves a note but not a full one gets a **stub**: frontmatter, a one-line definition, a `[[wikilink]]` to the main note.

## Frontmatter

`title`, `date` (a real `YYYY-MM-DD`), `tags`, `type` (see table), `status`, and `source` (except ADRs). `status`: `current | draft | deprecated | superseded`; for ADRs `draft | accepted | rejected | superseded`. Never delete a note: set `status: superseded`, link to its replacement and create the new note.

## ADRs

File `adr-<NNN>-<slug>.md`, title `ADR-<NNN> — <subject>`, NNN unique and following the last ADR; body Context, Decision, Consequences. Create one **only** for a clear structural decision: a library or tool replacing an existing one, an explicitly rejected documented alternative, a decided migration. Not for a knowledge update, an exploration without decision, a confirmation of current practice or a comparison without a conclusion.

## Index

Every note creation updates `docs/wiki/_Index.md` in the same change: one row per note in "Recent notes" as `| <date> | [[name]] | <keywords> |`, and the matching entry removed from "Topics to document".

## Reading the wiki

Read `_Index.md` first, then select notes by title, tags, `[[wikilinks]]` and targeted `grep`; never the whole wiki. Prefer `decisions/` (binding), then `features/`, `api/`, `architecture/`. Extract only actionable constraints. If nothing relevant exists, say so instead of inventing context.

## Pre-delivery checklist

- no personal name and no ticket identifier anywhere in a produced note
- every internal link is a `[[wikilink]]` that resolves to an existing note
- lowercase-hyphenated file names, complete valid frontmatter, index updated, no template placeholder left (`YYYY-MM-DD`, `ADR-NNN`, empty `title`)
