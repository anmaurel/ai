---
description: Propose an API contract between a client and a backend for a user story
---

Propose the API contract needed for this user story (ticket reference, plain description, or spec/wiki note path), scanning both the consuming codebase and the backend codebase:

$ARGUMENTS

Ask the user directly with the question tool only when you are blocked or when this workflow calls for a question: at most 4 questions per round, your likely answer first as the recommended option. Never ask to confirm what you can reasonably assume.

Given a user story (ticket reference, plain description, or path to an existing spec/wiki note), propose the API contract it needs: which endpoint(s) to extend or create, the exact request/response fields, their types and nullability, and where each side (consumer and provider) should implement them — grounded in what actually exists in both codebases today, not invented from the ticket text alone.

The output is a wiki note under `docs/wiki/api/`, not a spec and not code. It exists so consumer-side work can start against a fixed, documented shape before the provider implements it, and so the provider team has a concrete field-by-field target instead of a vague description.

If the input is empty, ask what user story, feature, or ticket to build the contract for.

## Provider repository location

Read the "Related repositories" section of `AGENTS.md` for the local path of the provider (backend) codebase. If it is not documented or not present at that path, say so explicitly in the final report and proceed on consumer-side evidence only — do not invent provider file paths or class names you have not actually read.

If this repository is itself the provider, treat the consuming codebase the same way (listed in "Related repositories").

## Input handling

- **Ticket reference**: if an issue-tracker MCP server is available (see "Issue tracker integration" in `AGENTS.md`), read the ticket — title, description, acceptance criteria, sub-tasks. For each sub-task about provider work, check its description for a linked merge/pull request; if found, locate it in the provider repo (`git log --all --oneline | grep <key>`) and read the diff for exact field names/types/nullability. If no tracker tool is available, ask the user to paste the ticket content.
- **Plain description**: use it directly as the feature/contract scope.
- **Path to a spec or wiki note**: read it for scope, existing field names, and any `[[wikilinks]]` to existing API notes.

## Steps

1. **Ground in existing project knowledge.** Read `docs/wiki/_Index.md`, then grep `docs/wiki/` for the feature's domain keywords. Read at most the 3-5 clearly relevant notes (prioritize `api/` and `features/` notes) — do not read the whole wiki. If a note already documents part of this contract, treat this as an update, not a fresh invention.

2. **Scan the consumer side for what already exists.** Identify:
   - The exact client/API module and method already called, and its current response type.
   - Fields the story seems to need that **already exist** under the current contract — do not propose these as new; call this out explicitly so the contract doesn't duplicate or shadow existing fields.
   - The existing mapping pattern from wire format to domain model used elsewhere (naming case, constructors/mappers), so the proposal matches project convention.

3. **Scan the provider side for ground truth.** Do not guess field names or endpoint paths from the consumer's assumptions — read the actual provider source. At minimum:
   - Find the handler(s) of the relevant endpoint(s): exact file path, HTTP methods, request/response type names.
   - Find the response type and list its current fields, so new fields are clearly additive and not renames of something that already exists under a different name.
   - For any writable field, find the existing write path (handler branch + persistence layer) for a comparable existing field, and reuse that pattern rather than inventing a new mechanism.
   - Check for any existing integration (queue consumer, outbound client, feature flag) that might already carry some of the needed data under different field names — a common source of "greenfield-looking but actually half-exists" fields.
   - Check the serialization convention (implicit naming-case conversion vs explicit annotations) so the proposed wire names are guaranteed, not assumed.
   - Search `git log --all` for the ticket key or close synonyms to confirm whether provider work has already started (a branch, a WIP commit) before declaring something greenfield.
   - Delegate this scan to the `explore` subagent when the provider repo is large or the relevant area is unclear, with a narrow prompt (exact types/keywords to find, exact questions to answer) — do not ask it to explore the whole repo.

4. **Reconcile.** For each field the story implies:
   - Exists identically on both sides already → note it, do not add to the contract.
   - Exists on one side only → the contract must bridge it (name the mapping).
   - Exists nowhere → genuinely new; propose provider-side type + consumer-side type + nullability.
   - Ticket/source-doc wording is internally inconsistent (e.g. a field's technical name contradicts its documented label) → flag it explicitly as an assumption to confirm, state which reading the contract assumes, and why.

5. **Write the contract note.** Read `docs/wiki/Templates/api-note.md` and follow it. Required content:
   - **Endpoints** table: existing endpoints being extended (marked "to extend") vs genuinely new/proposed ones (marked "proposed — not confirmed"), one row each.
   - **Data models**: the consumer-side type definitions (additive fields only, all optional/nullable unless the story clearly requires otherwise) and, in a **Codebase impact** section, the exact provider file paths and type additions needed, with the write-path pattern to mirror.
   - Explicitly state which fields are reused/existing (not duplicated) and which are new, on both sides.
   - **Open questions**: anything not confirmed by an actual owner/route/merged code — architectural choices left to the provider team, ambiguous naming, unconfirmed paths.
   - **Raw notes / citations**: what was verified by directly reading source (provider code, git log) vs what is inferred from ticket/doc text — be explicit about which is which.
   - Status: `draft` unless every field and endpoint is confirmed by already-merged code on both sides.

6. **Apply wiki conventions strictly** (same as `/wiki`): no personal names, no issue-tracker/ticket references anywhere in the note (content, tags, metadata, citations — rephrase citations without naming their author or the ticket), `[[wikilink]]` internal links only, lowercase-hyphenated filename.

7. **Link and index.**
   - Update `docs/wiki/_Index.md` ("Recent notes", today's date, one-line description with keywords).
   - Link the new note from any existing feature note or spec file that clearly consumes this contract (`[[new-note-name]]` added to their "Consumed APIs"/"Wiki links" section).

## Final report

- Note created/updated (path)
- Endpoints: which are extended vs proposed-new
- Fields: which already existed on both sides (reused, not duplicated), which existed on one side only (bridged), which are genuinely new
- Provider discoveries that change the shape of the work (e.g. an existing inbound integration that half-covers a field, an existing override pattern to reuse for a new writable field)
- Known ambiguities/inconsistencies flagged, and which reading the contract assumes
- Gaps: ticket not found, provider repo not found, no linked merge request, wiki notes skipped due to budget — anything that means part of the contract is inference rather than verified fact
