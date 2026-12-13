---
description: Lint docs/wiki for broken links, orphans, index drift, convention violations and stale notes; add --fix for safe mechanical fixes
argument-hint: "[--fix] [folder | note]"
---

Lint the project wiki (whole `docs/wiki/` by default, or the folder / note given below). Apply the safe mechanical fixes only when `--fix` is present:

$ARGUMENTS

Audit the project wiki in `docs/wiki/`.

The arguments above give an optional scope (a folder or a note under `docs/wiki/`; empty = the whole wiki) and an optional `--fix` flag.

## Operating rules

- Read `AGENTS.md` first (wiki conventions), then `docs/wiki/_Index.md` and the matching file in `docs/wiki/Templates/` when you need a note's expected shape.
- If `docs/wiki/` does not exist, or holds nothing besides `_Index.md` and `Templates/`, report "Nothing to lint" and stop.
- **Report only, unless `--fix` is present.** Without it, edit nothing.
- Edit only inside `docs/wiki/`. Never touch `Templates/`. Never delete or rename a note, and never rewrite note content beyond the safe fixes listed below.
- Use Bash only for read-only listing and comparison (`find`, `grep`, `ls`, `sort`, `comm`). Prefer these commands over reading every note: they keep the audit exhaustive and cheap. Read a note only to confirm a finding or to apply a fix.
- Even when linting the whole wiki, scope findings to the requested folder or note when one was given, but resolve links against the whole wiki.

## Checks

Note name = file name without `.md`. Wikilinks carry no path, so a note name must be unique across all folders. Exclude `Templates/` and `_Index.md` from the inventory.

1. **Inventory**: list every note with `find docs/wiki -name '*.md'`. A duplicated name is blocking.
2. **Dangling wikilinks**: extract every `[[target]]` (`[[target|alias]]` and `[[target#heading]]` resolve to `target`) with `grep -rnoE '\[\[[^]]+\]\]' docs/wiki --include='*.md'`, ignoring `Templates/`. A target that matches no note is blocking. A target that matches one note only after case or extension normalization (`[[Foo.md]]`, `[[Auth-Flow]]`) is fixable.
3. **Non-wikilink internal links**: Markdown links to a `.md` file (`[x](../api/foo.md)`) break the wikilink convention. Non-blocking, fixable when the target resolves to exactly one note.
4. **Orphans**: a note with no inbound wikilink from another note and no entry in `_Index.md`. Non-blocking. Self-links do not count.
5. **Index drift**:
   - a note missing from the `Recent notes` table of `_Index.md` (fixable)
   - an index row pointing to a note that does not exist (blocking)
   - a `Topics to document` entry that now has a note (fixable)
6. **Frontmatter**: every note has frontmatter with the fields of its template (`title`, `date`, `tags`, `type`, `status`, plus `source` except for ADRs). `type` matches the folder (`api` → `api`, `features` → `feature`, `architecture` → `architecture`, `decisions` → `decision`). `status` is one of the template's values (ADRs: `draft | accepted | rejected | superseded`; others: `current | draft | deprecated | superseded`). `date` is a real `YYYY-MM-DD`. A missing or invalid field is blocking.
7. **Naming**: lowercase words separated by hyphens. ADR files are `adr-NNN-<slug>.md` with a unique NNN matching the `ADR-NNN` in the title; gaps in the numbering are non-blocking.
8. **Supersession**: a note with `status: superseded` must link to its replacement. Notes linking to a superseded note are non-blocking findings ("links to superseded note, consider the replacement").
9. **Stale notes**: `draft` notes older than 90 days (compare `date` with today's date) and notes with `status: deprecated` still linked from current notes. Non-blocking.
10. **Template residue**: leftover placeholders such as `YYYY-MM-DD`, `ADR-NNN`, `title: ''`, `path/to/module/` in a real note. Blocking for `title` and `date`, non-blocking otherwise. Deliberately minimal stub notes are not a finding.
11. **Convention leakage** — report as *possible*, never auto-fix:
    - ticket-like identifiers (`[A-Z][A-Z0-9]+-[0-9]+`) and issue-tracker URLs (`/browse/`, `/issues/`, `/-/issues`); ignore well-known technical tokens (`UTF-8`, `SHA-256`, `ISO-8601`, `HTTP-2`…)
    - personal names or handles: frontmatter keys such as `author`, `owner`, `reviewer`, `assignee`, `created_by`, `@handle` mentions, `Author:` lines
12. **Stale code references**: backticked paths under `Codebase impact` / `Affected files` sections that no longer exist in the repository (check with `ls`). Non-blocking, "possibly stale". Skip placeholders and wildcard patterns.

## Safe fixes (only with `--fix`)

Apply these and nothing else, then list each one in the report:

- add each unindexed note to the `Recent notes` table of `_Index.md` as `| <note date> | [[name]] | <tags> |`, matching the existing table format
- remove `Topics to document` entries that now have a note
- rewrite a wikilink whose target differs from an existing note only by case or by a `.md` extension
- rewrite a Markdown link to a wiki note as `[[name]]` when it resolves to exactly one note

Everything else (dangling links, frontmatter, naming, orphans, supersession, leakage, stale references) stays a finding: it needs a human decision, a new note (`/wiki`) or a rename.

## Output contract

Each finding is `path:line — description`.

- Scope and counts (notes scanned, findings per severity)
- Blocking
- Non-blocking
- Possible convention violations (to confirm)
- Fixes applied (only with `--fix`)
- Suggested next actions
- Explicit "No findings" if the wiki is clean
