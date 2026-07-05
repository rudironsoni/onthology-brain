#!/usr/bin/env python3
"""Ontology brain lint gate.

Every brain change should pass this script with "0 problems".

Checks:
  1. no local link resolves outside the brain;
  2. no absolute local links or file: URIs;
  3. no Obsidian wikilinks;
  4. every relative Markdown link target exists;
  5. every heading anchor matches the target page;
  6. no orphan non-meta pages;
  7. no unknown top-level frontmatter keys;
  8. supersedes and superseded_by are mirrored;
  9. index.md matches build_index.py output.

Usage: python3 .claude/skills/brain-lint/scripts/wiki_link_check.py [brain-root]
"""
from __future__ import annotations

import os
import re
import sys

META = {"README.md", "AGENTS.md", "CLAUDE.md", "index.md", "log.md", "ontology.md"}

LINK_TYPES = {
    "part_of", "has_part", "depends_on", "blocks", "targets",
    "owned_by", "owns", "applies", "derived_from",
    "supersedes", "superseded_by", "relates_to",
}
KNOWN_META = {"type", "tags", "aliases", "updated", "status", "external_id", "sources", "summary"}
ALLOWED_KEYS = LINK_TYPES | KNOWN_META


def find_root(start: str) -> str:
    path = os.path.realpath(start)
    while True:
        if os.path.exists(os.path.join(path, "ontology.md")) and os.path.isdir(os.path.join(path, "objects")):
            return path
        parent = os.path.dirname(path)
        if parent == path:
            sys.exit("error: could not locate brain root above " + start)
        path = parent


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def slugify(heading: str) -> str:
    value = re.sub(r"[^a-z0-9 \-]", "", heading.strip().lower())
    return re.sub(r" +", "-", value).strip("-")


def frontmatter(text: str) -> str:
    match = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
    return match.group(1) if match else ""


def top_level_keys(fm: str) -> list[str]:
    return [
        match.group(1)
        for line in fm.split("\n")
        if (match := re.match(r"^([A-Za-z_][A-Za-z0-9_]*):", line))
    ]


def fm_value(fm: str, key: str) -> str:
    match = re.search(rf"^{key}:\s*(.+?)\s*$", fm, re.M)
    return match.group(1).strip() if match else ""


def relation_targets(fm: str, page_dir: str) -> dict[str, list[str]]:
    rels: dict[str, list[str]] = {}
    current = None
    for line in fm.split("\n"):
        key_match = re.match(r"^([a-z_]+):\s*$", line)
        if key_match:
            current = key_match.group(1) if key_match.group(1) in LINK_TYPES else None
            continue
        if re.match(r"^[A-Za-z_]", line):
            current = None
            continue
        if current:
            item_match = re.match(r'^\s+- "\[[^\]]+\]\(([^)]+)\)"', line)
            if item_match:
                rels.setdefault(current, []).append(
                    os.path.realpath(os.path.join(page_dir, item_match.group(1)))
                )
    return rels


def read_pages(root: str) -> dict[str, str]:
    pages: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for filename in filenames:
            if filename.endswith(".md"):
                path = os.path.join(dirpath, filename)
                with open(path, encoding="utf-8") as handle:
                    pages[path] = handle.read()
    return pages


def main() -> int:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    root = (
        os.path.realpath(sys.argv[1])
        if len(sys.argv) > 1 and os.path.isdir(sys.argv[1])
        else find_root(os.path.dirname(os.path.abspath(__file__)))
    )
    raw = read_pages(root)
    pages = {path: strip_code(text) for path, text in raw.items()}
    slugs = {
        path: {slugify(match.group(1)) for match in re.finditer(r"^#{1,6} (.+)$", text, re.M)}
        for path, text in pages.items()
    }

    problems: list[str] = []
    seen_page_slugs: dict[str, str] = {}
    for path in raw:
        page_slug = os.path.basename(path)[:-3]
        if page_slug in seen_page_slugs:
            problems.append(f"dup-slug       {os.path.relpath(path, root)}: {page_slug}")
        seen_page_slugs[page_slug] = path

    rels: dict[str, dict[str, list[str]]] = {}
    status_by_page: dict[str, str] = {}
    for path, text in raw.items():
        fm = frontmatter(text)
        rels[os.path.realpath(path)] = relation_targets(fm, os.path.dirname(path))
        status = fm_value(fm, "status")
        if status:
            status_by_page[os.path.realpath(path)] = status

    inbound: set[str] = set()

    for path, text in pages.items():
        rel = os.path.relpath(path, root)
        for match in re.finditer(r"\[\[[^\]]+\]\]", text):
            problems.append(f"wikilink       {rel}: {match.group(0)[:60]}")
        for line in text.split("\n"):
            for match in re.finditer(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(([^)\s]+)(?:\s[^)]*)?\)(?::\s*(.*))?", line):
                raw_target = match.group(1)
                target, _, fragment = raw_target.partition("#")
                if not target:
                    continue
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                if target.startswith(("file:", "/")):
                    problems.append(f"absolute       {rel}: {raw_target[:80]}")
                    continue
                resolved = os.path.realpath(os.path.join(os.path.dirname(path), target))
                if not resolved.startswith(root + os.sep):
                    problems.append(f"escapes        {rel}: {raw_target[:80]}")
                    continue
                if not os.path.exists(resolved):
                    problems.append(f"broken         {rel}: {raw_target[:80]}")
                    continue
                inbound.add(resolved)
                if fragment and resolved in slugs and fragment not in slugs[resolved]:
                    problems.append(f"bad-anchor     {rel}: {raw_target[:90]}")

                annotation = match.group(2)
                if annotation and resolved in status_by_page and os.path.realpath(path) != resolved:
                    stated = annotation.strip().split(" - ", 1)[0].strip()
                    truth = status_by_page[resolved]
                    if stated and stated.lower() in {truth.lower(), "done", "blocked", "active", "closed"}:
                        if stated.lower() != truth.lower():
                            problems.append(
                                f"status-drift   {rel}: says '{stated}' but "
                                f"{os.path.relpath(resolved, root)} has status '{truth}'"
                            )

    for path, text in raw.items():
        rel = os.path.relpath(path, root)
        for key in top_level_keys(frontmatter(text)):
            if key not in ALLOWED_KEYS:
                problems.append(f"bad-key        {rel}: unknown property '{key}'")

    inverses = {"supersedes": "superseded_by", "superseded_by": "supersedes"}
    for path, page_rels in rels.items():
        for key, inverse in inverses.items():
            for target in page_rels.get(key, []):
                if os.path.realpath(path) not in rels.get(target, {}).get(inverse, []):
                    target_label = os.path.relpath(target, root) if target.startswith(root) else target
                    problems.append(
                        f"missing-inverse {os.path.relpath(path, root)}: "
                        f"{key} -> {target_label} lacks {inverse}"
                    )

    for path in pages:
        if os.path.basename(path) in META and os.path.dirname(path) == root:
            continue
        if os.path.realpath(path) not in inbound:
            problems.append(f"orphan         {os.path.relpath(path, root)}")

    try:
        import build_index

        index_path = os.path.join(root, "index.md")
        current = open(index_path, encoding="utf-8").read() if os.path.exists(index_path) else ""
        if current != build_index.build(root):
            problems.append(
                "index-drift    index.md: stale, regenerate with "
                ".claude/skills/brain-lint/scripts/build_index.py"
            )
    except Exception as exc:
        problems.append(f"index-drift    index.md: check failed to run: {exc}")

    for problem in sorted(problems):
        print(problem)
    print(f"{len(problems)} problems across {len(pages)} pages")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
