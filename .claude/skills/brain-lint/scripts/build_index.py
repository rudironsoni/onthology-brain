#!/usr/bin/env python3
"""Generate ontology-brain index.md from page frontmatter.

index.md is derived. Edit pages, then regenerate.

Index fields:
  - title: first H1 in the page body
  - type: frontmatter `type:`
  - status: optional frontmatter `status:`
  - summary: optional frontmatter `summary:`
  - grouping: folder path and `part_of` when present

Usage:
  python3 .claude/skills/brain-lint/scripts/build_index.py
  python3 .claude/skills/brain-lint/scripts/build_index.py --check
"""
from __future__ import annotations

import os
import re
import sys

META = {"README.md", "AGENTS.md", "CLAUDE.md", "index.md", "log.md", "ontology.md"}

HEADER = """---
type: meta
---
# Ontology Brain Index

Catalog of pages by ontology area and object type. Read this first when answering from the brain, then follow typed links into the relevant pages.

**This file is generated** from page frontmatter by `.claude/skills/brain-lint/scripts/build_index.py`. Do not hand-edit it. Edit pages, then regenerate.
"""


def find_root(start: str) -> str:
    path = os.path.realpath(start)
    while True:
        if os.path.exists(os.path.join(path, "ontology.md")) and os.path.isdir(os.path.join(path, "objects")):
            return path
        parent = os.path.dirname(path)
        if parent == path:
            raise SystemExit("error: could not locate brain root above " + start)
        path = parent


def fm_and_body(text: str) -> tuple[str, str]:
    match = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
    return (match.group(1), text[match.end():]) if match else ("", text)


def fm_value(fm: str, key: str) -> str:
    match = re.search(rf"^{key}:\s*(.+?)\s*$", fm, re.M)
    value = match.group(1).strip() if match else ""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def part_of_slug(fm: str) -> str:
    match = re.search(r'^part_of:\n\s+- "\[([^\]]+)\]', fm, re.M)
    return match.group(1) if match else ""


def collect(root: str) -> list[dict[str, str]]:
    pages: list[dict[str, str]] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for filename in sorted(filenames):
            if not filename.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, filename), root).replace(os.sep, "/")
            if rel in META:
                continue
            text = open(os.path.join(dirpath, filename), encoding="utf-8").read()
            fm, body = fm_and_body(text)
            h1 = re.search(r"^# (.+)$", body, re.M)
            pages.append({
                "rel": rel,
                "slug": filename[:-3],
                "type": fm_value(fm, "type") or "unknown",
                "status": fm_value(fm, "status"),
                "summary": fm_value(fm, "summary"),
                "title": h1.group(1).strip() if h1 else filename[:-3],
                "part_of": part_of_slug(fm),
                "area": rel.split("/", 1)[0],
            })
    return pages


def item_line(page: dict[str, str]) -> str:
    suffix = []
    if page["status"]:
        suffix.append(page["status"])
    if page["summary"]:
        suffix.append(page["summary"])
    tail = ": " + " - ".join(suffix) if suffix else ""
    return f"- [{page['title']}]({page['rel']}){tail}"


def build(root: str) -> str:
    pages = collect(root)
    by_type: dict[str, list[dict[str, str]]] = {}
    for page in pages:
        by_type.setdefault(page["type"], []).append(page)

    out = [HEADER]

    object_pages = [page for page in pages if page["area"] == "objects"]
    out.append("\n## Objects\n")
    if object_pages:
        object_types = sorted({page["type"] for page in object_pages})
        for object_type in object_types:
            out.append(f"\n### {object_type.title()}\n")
            out.extend(item_line(page) for page in sorted(by_type[object_type], key=lambda p: p["slug"]))
    else:
        out.append("No object pages yet.")

    for area, heading in [("concepts", "Concepts"), ("sources", "Sources")]:
        items = sorted([page for page in pages if page["area"] == area], key=lambda p: p["slug"])
        out.append(f"\n## {heading}\n")
        if items:
            out.extend(item_line(page) for page in items)
        else:
            out.append(f"No {area[:-1]} pages yet.")

    out.append("\n## Meta\n")
    out.extend([
        "- [README](README.md): human orientation.",
        "- [Ontology definition](ontology.md): local schema model.",
        "- [Agent protocol](AGENTS.md): maintenance workflows.",
    ])
    return "\n".join(out).rstrip() + "\n"


def main() -> int:
    root = find_root(os.path.dirname(os.path.abspath(__file__)))
    generated = build(root)
    index_path = os.path.join(root, "index.md")
    current = open(index_path, encoding="utf-8").read() if os.path.exists(index_path) else ""
    if "--check" in sys.argv[1:]:
        if current != generated:
            print("index-drift: index.md is stale; regenerate with build_index.py")
            return 1
        print("index.md is up to date")
        return 0
    open(index_path, "w", encoding="utf-8").write(generated)
    print(f"index.md regenerated ({generated.count(chr(10))} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
