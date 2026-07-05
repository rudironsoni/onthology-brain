---
type: meta
---
# Ontology Definition

This brain is modeled on the Palantir Foundry Ontology, adapted from a runtime semantic graph to interlinked Markdown.

The mapping is a lens, not a runtime. Object types become folders, objects become pages, properties become frontmatter, links become typed frontmatter lists, action types become `log.md` entries, functions become reusable concept pages, and integrated data sources become source pages.

## Mapping

| Palantir Ontology | Markdown Brain |
|---|---|
| Ontology | `objects/`, `concepts/`, and `sources/` |
| Object type | leaf folder under `objects/` |
| Object | one Markdown page |
| Object View | page body plus `## See also` |
| Property | frontmatter key |
| Shared property | `type`, `tags`, `updated`, optional `summary` |
| Link type | top-level frontmatter list property |
| Link | one Markdown link in that list |
| Action type | `log.md` op |
| Function | `concepts/` page |
| Integrated data source | `sources/` page |

Semantic elements are `objects/` and typed links. Kinetic elements are `log.md` actions and reusable logic in `concepts/`.

## Properties

Shared properties:

- `type`: page type or object type.
- `tags`: searchable labels.
- `updated`: date of last meaningful content update.
- `summary`: optional one-line hook shown in generated `index.md`.
- `aliases`: optional alternative names.

Optional properties:

- `status`: lifecycle state when the object has one.
- `external_id`: stable ID from an outside system.
- `sources`: URLs or durable source identifiers.

Store each property on the object where it semantically belongs. Do not copy a value maintained elsewhere. Link to its canonical home instead.

## Link Types

| Link type | Inverse | Meaning |
|---|---|---|
| `part_of` | `has_part` | hierarchy |
| `depends_on` | `blocks` | ordering or dependency |
| `targets` | none | actor, work item, or decision changes or acts on the object |
| `owned_by` | `owns` | responsibility |
| `applies` | none | object uses a concept or method |
| `derived_from` | none | page came from a source |
| `supersedes` | `superseded_by` | replacement |
| `relates_to` | none | meaningful generic association |

Use `targets` only when the target is acted on or changed. Use `relates_to` for outside tools, products, or references that are connected but not modified.

Typed links are flat top-level YAML lists whose values are quoted relative Markdown links.

```yaml
depends_on:
  - "[source-quality](../../concepts/source-quality.md)"
```

Adding a link type requires updating this table and the linter vocabulary.

## Interfaces

Interfaces describe a shape shared by multiple object types. Add an interface only when at least two object types clearly share a workflow or required properties.

Initial interfaces:

- `Stateful object`: carries `status` and needs refresh.
- `Knowledge artifact`: is derived from one or more sources.
- `Reusable logic`: can be applied by objects and decisions.

## Normalization Rule

Every fact has one canonical home. Other pages link to it. Do not copy facts maintained elsewhere unless the duplicate is explicitly labeled as a dated snapshot.

Relationships with their own dates, roles, status, or evidence should become pages rather than overloaded link values.

## See Also

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [index.md](index.md)
