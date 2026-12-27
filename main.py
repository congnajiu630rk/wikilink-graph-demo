# wikilink-graph-demo: parse [[wiki links]] in Markdown notes -> link graph
import re
import sys
from collections import defaultdict
from pathlib import Path

WIKI_LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")


def parse_notes(root: str) -> dict:
    """Walk *.md files, collect outgoing wiki links per note."""
    graph = defaultdict(set)
    for path in Path(root).rglob("*.md"):
        name = path.stem
        text = path.read_text(encoding="utf-8", errors="ignore")
        for target in WIKI_LINK.findall(text):
            target = target.strip()
            graph[name].add(target)
            graph[target]  # keep dangling targets as nodes too
    return graph


def build_backlinks(graph: dict) -> dict:
    rev = defaultdict(set)
    for src, targets in graph.items():
        for t in targets:
            rev[t].add(src)
    return rev


def find_orphans(graph: dict, rev: dict) -> list:
    has_outgoing = {n for n, ts in graph.items() if ts}
    return sorted(n for n in graph if n not in has_outgoing and not rev[n])


def main() -> None:
    root = sys.argv[1] if len(sys.argv) > 1 else "notes"
    graph = parse_notes(root)
    rev = build_backlinks(graph)
    links = sum(len(v) for v in graph.values())
    print(f"notes={len(graph)} links={links}")
    for note in sorted(graph):
        print(f"{note} -> {sorted(graph[note])} | backlinks={sorted(rev[note])}")
    orphans = find_orphans(graph, rev)
    print("orphans:", ", ".join(orphans) or "none")


if __name__ == "__main__":
    main()
