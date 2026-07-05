# Ontology Structural Guidance

Model the domain, not the source format. A source may contain rows, messages, sections, or documents, but the ontology should describe the real things those source records refer to.

## Object Type Rules

- Use singular concrete nouns.
- Create types when there is at least one real instance.
- Split types when they have different lifecycles or relationships.
- Merge types when they only differ by source format.

## Property Rules

- Put a property on the object that owns the fact.
- Do not copy a maintained value to convenience pages.
- If a value changes often, make the source and update rule clear.
- Use `summary:` only for stable index hooks, not volatile prose.

## Link Rules

- Use typed links for navigable relationships.
- Prefer specific links over `relates_to`.
- Use `targets` only when the source object acts on or changes the target.
- Mirror `supersedes` and `superseded_by`.
- Promote a relationship to its own object when it has dates, status, owner, or evidence.
