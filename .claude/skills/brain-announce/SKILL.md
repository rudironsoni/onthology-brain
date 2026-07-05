---
name: brain-announce
description: Draft outbound announcements from ontology-brain facts. Use when asked to announce, summarize for others, write an update, or turn brain facts into a reviewable message.
---

# Brain Announce

Use this skill to draft outbound messages from brain facts.

## Rules

1. Facts come from the brain. Read canonical pages first.
2. If the brain is stale, update it through `brain-ingest` before drafting.
3. Draft only. Do not send messages directly.
4. Link durable external sources when available. Avoid linking local-only paths for an external audience.

## Workflow

1. Identify the audience and channel from the user request. If not specified, draft plain text for human review.
2. Read `index.md`, then the canonical pages and source summaries.
3. Preserve uncertainty labels and absolute dates.
4. Write a concise draft with:
   - headline fact;
   - what changed;
   - why it matters;
   - action needed, or explicitly no action needed;
   - source links or references.
5. If drafting revealed missing or stale brain facts, stop and run `brain-ingest` first.

## Style

- Direct and concrete.
- Facts before adjectives.
- Short sections or bullets for scanning.
- No unsupported claims.
