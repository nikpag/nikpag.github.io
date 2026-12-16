#!/usr/bin/env python3
"""Fail if any CV item breaks across pages.

An item is one entry of the CV (fellowshipItem, menteeItem, publicationItem,
rSubsection, serviceItem, teachingItem): heading, dates, supervisor or
professor, description. main.tex writes a mark into its first line and another
after its last line, and each mark records the page it was shipped out on, in
<job>.items:

    item 12 rSubsection endline 361 start page 1
    item 12 rSubsection endline 361 end page 2

This script reads that file after the build. An item whose two marks are on
different pages broke across a page break; so did one with a missing mark.
It needs only Python 3's standard library.

Usage: check_item_breaks.py [main.items] [main.tex]
Exit status: 0 if no item breaks across pages, 1 if one does, 2 if the marks
file is missing or older than main.tex (rebuild first).
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

MARK = re.compile(r"^item (\d+) (\S+) endline (\d+) (start|end) page (\S+)$")


def item_heading(tex_lines, kind, endline):
    """First line of the item's body in main.tex, to say which item it is."""
    i = endline - 1  # 0-based index of the \end{kind} line
    while i >= 0 and f"\\begin{{{kind}}}" not in tex_lines[i]:
        i -= 1
    for line in tex_lines[i + 1:endline]:
        text = line.strip()
        if text and not text.startswith("%"):
            return text if len(text) <= 90 else text[:87] + "..."
    return "?"


def main():
    items_path = Path(sys.argv[1] if len(sys.argv) > 1 else "main.items")
    tex_path = Path(sys.argv[2] if len(sys.argv) > 2 else items_path.with_suffix(".tex"))
    if not items_path.exists():
        print(f"check_item_breaks: {items_path} not found: build the CV first (make -C cv)")
        return 2
    if tex_path.exists() and items_path.stat().st_mtime < tex_path.stat().st_mtime:
        print(f"check_item_breaks: {items_path} is older than {tex_path}: rebuild the CV first")
        return 2

    marks = defaultdict(dict)  # item number -> {"kind", "endline", "start", "end"}
    for n, line in enumerate(items_path.read_text().splitlines(), 1):
        m = MARK.match(line.strip())
        if not m:
            print(f"check_item_breaks: {items_path}:{n}: unexpected line: {line!r}")
            return 2
        num, kind, endline, which, page = m.groups()
        item = marks[int(num)]
        item.update(kind=kind, endline=int(endline))
        item[which] = page
    if not marks:
        print(f"check_item_breaks: {items_path} has no items: is main.tex using \\cvKeepItem?")
        return 2

    tex_lines = tex_path.read_text().splitlines() if tex_path.exists() else []
    broken = []
    for num in sorted(marks):
        item = marks[num]
        start, end = item.get("start"), item.get("end")
        if start is None or end is None or start != end:
            where = f"pages {start or '?'}-{end or '?'}"
            heading = item_heading(tex_lines, item["kind"], item["endline"]) if tex_lines else "?"
            broken.append(f"  item {num} ({item['kind']} ending at {tex_path.name}:{item['endline']}), "
                          f"{where}: {heading}")
    pages = sorted({p for item in marks.values() for k in ("start", "end") if (p := item.get(k))}, key=int)
    if broken:
        print(f"check_item_breaks: FAIL: {len(broken)} of {len(marks)} items break across pages:")
        print("\n".join(broken))
        return 1
    print(f"check_item_breaks: OK: none of the {len(marks)} items breaks across pages "
          f"(pages {pages[0]}-{pages[-1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
