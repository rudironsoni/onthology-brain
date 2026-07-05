---
type: meta
---
# Ontology Brain: Schema and Maintenance Protocol

This directory is an LLM-maintained knowledge base modeled on the Palantir Foundry Ontology and adapted to Markdown. Agents working here should read this file first, then `ontology.md`.

The goal is a disciplined semantic graph. Raw material is summarized into durable pages, facts live in one canonical place, relationships are explicit typed links, and `index.md` is generated from page frontmatter.

## Layers

1. Raw sources: external material provided by the user or fetched from connected tools. Raw sources are not edited here.
2. The brain: this directory, made of interlinked Markdown pages under `objects/`, `concepts/`, and `sources/`.
3. The schema: this file plus `ontology.md`.

## Directory Layout

```text
ontology-brain/
  AGENTS.md
  CLAUDE.md -> AGENTS.md
  README.md
  ontology.md
  index.md
  log.md
  objects/
  concepts/
  sources/
  .claude/skills/
```

Scripts exist as skill assets only:

- lint and index generation: `.claude/skills/brain-lint/scripts/`
- link repair: `.claude/skills/brain-ingest/scripts/`

## Page Kinds

- `objects/`: real-world things with identity, such as projects, products, systems, people, teams, decisions, initiatives, tools, and repositories.
- `concepts/`: reusable logic, methods, patterns, principles, and mental models.
- `sources/`: faithful summaries of one raw source or source bundle.

The leaf folder under `objects/` is the object type. Create object-type folders only when the first instance exists. Prefer concrete singular names.

An object can intentionally omit `part_of` when it is standalone. Make that explicit in the body and ensure it appears in generated `index.md`.

## Page Format

```yaml
---
type: concept | source | <object-type>
tags: []
aliases: []
updated: YYYY-MM-DD
status: optional-status
external_id: optional-stable-id
summary: optional one-line index hook
sources:
  - https://example.com/source
part_of:
  - "[parent](../parent-type/parent.md)"
---
# Title
```

Required shared properties are `type`, `tags`, and `updated`. Optional shared properties are `aliases`, `status`, `external_id`, `summary`, and `sources`.

Use `summary:` only for a stable one-line hook worth showing in generated `index.md`.

## Typed Links

Relationships are top-level frontmatter list properties. Values are quoted relative Markdown links. Do not use nested relation maps.

Allowed link types:

- `part_of` and `has_part`: hierarchy.
- `depends_on` and `blocks`: ordering or dependency.
- `targets`: a work item, decision, or action changes or acts on the target object.
- `owned_by` and `owns`: responsibility.
- `applies`: object uses a concept or method.
- `derived_from`: summary or synthesis came from a source.
- `supersedes` and `superseded_by`: replacement. These must be mirrored on both pages.
- `relates_to`: last resort for meaningful association when no sharper type fits.

Use `relates_to`, not `targets`, for external products or references that are merely integrated with or mentioned but not changed.

Adding a new link type requires updating both `ontology.md` and `.claude/skills/brain-lint/scripts/wiki_link_check.py` in the same change.

## Link Convention

Use relative Markdown links, not `[[wikilinks]]`, inside this brain. Links must be relative to the linking file and must stay inside `ontology-brain/`.

## Workflows

### Ingest

Use when a new source or changed object should update the brain.

1. Identify the canonical page for each fact.
2. Create or update a `sources/` page when the raw input is durable enough to cite.
3. Update object and concept pages only with facts that belong there.
4. Propagate references: search for the object name, stable ID, and page slug, then update stale prose and typed links.
5. Regenerate `index.md`: `python3 .claude/skills/brain-lint/scripts/build_index.py`.
6. Append `log.md`: `## [YYYY-MM-DD] ingest | <title>`.
7. Run `python3 .claude/skills/brain-lint/scripts/wiki_link_check.py`.

### Query

Use when answering from the brain.

1. Start with `index.md`.
2. Follow typed links before broad grep.
3. Prefer canonical pages over pages that merely mention an object.
4. Carry `[INFERENCE]`, `[SPECULATION]`, and `[UNVERIFIED]` labels into the answer.
5. If the answer required durable synthesis, file it back and run the ingest workflow.

### Refresh

Use when reconciling a group of sources.

1. Determine the source set, object types, date window, or folders.
2. Re-read changed or relevant raw sources.
3. Update canonical pages and propagated references.
4. Regenerate `index.md`.
5. Append `log.md`: `## [YYYY-MM-DD] refresh | <title>`.
6. Run the lint gate.

### Lint

Use the `brain-lint` skill. The mechanical gate checks links, orphans, frontmatter vocabulary, mirrored replacement links, and generated index drift. The semantic layer checks duplicated facts, stale copied values, ontology anti-patterns, and source gaps.

```bash
python3 .claude/skills/brain-lint/scripts/wiki_link_check.py
```

### Announce

Use `brain-announce` when turning brain facts into an outbound draft. The draft must be based on canonical brain pages. If the brain is stale, update it first.

## Index and Log

`index.md` is generated. Never hand-edit it. Regenerate with:

```bash
python3 .claude/skills/brain-lint/scripts/build_index.py
```

`log.md` is append-only. Use:

```text
## [YYYY-MM-DD] <op> | <title>
```

Allowed ops: `ingest`, `query`, `lint`, `update`, `create`, `reorg`, `refresh`, `announce`.

## Discipline

- Store each fact once.
- Use absolute dates.
- Label uncertainty as `[INFERENCE]`, `[SPECULATION]`, or `[UNVERIFIED]`.
- Use `[CORRECTION]` when fixing a previously wrong or unlabeled claim.
- Prefer concrete domain nouns over generic names like `entity`, `item`, or `record`.
- Touch only pages required by the requested change.
