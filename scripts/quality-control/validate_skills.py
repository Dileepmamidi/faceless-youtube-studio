#!/usr/bin/env python3
"""Check that every SKILL.md has valid front matter (name and description) and that the name matches its folder.

Exit code 0 when all skills are valid, 1 otherwise.
"""
import argparse
import re
import sys
from pathlib import Path


def parse_front_matter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None
    out = {}
    for line in m.group(1).splitlines():
        k, sep, v = line.partition(":")
        if sep:
            out[k.strip()] = v.strip()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = Path(args.root)
    problems, found = [], 0
    for p in sorted(root.rglob("SKILL.md")):
        if any(part in {"node_modules", ".git", "history"} for part in p.parts):
            continue
        found += 1
        text = p.read_text(encoding="utf-8")
        fm = parse_front_matter(text)
        rel = p.relative_to(root)
        if fm is None:
            problems.append(f"{rel}: missing front matter")
            continue
        for key in ("name", "description"):
            if not fm.get(key):
                problems.append(f"{rel}: front matter has no '{key}'")
        name = fm.get("name", "")
        if name and not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
            problems.append(f"{rel}: name '{name}' should be lowercase letters, digits and hyphens")
        if name and p.parent.name != name:
            problems.append(f"{rel}: name '{name}' does not match its folder '{p.parent.name}'")
        if len(fm.get("description", "")) > 1024:
            problems.append(f"{rel}: description is longer than 1024 characters")
        if len(text.splitlines()) > 500:
            problems.append(f"{rel}: more than 500 lines; move detail into a referenced file")
    for p in problems:
        print("FAIL", p)
    print(f"{found} skill file(s) checked, {len(problems)} problem(s)")
    sys.exit(1 if problems or found == 0 else 0)


if __name__ == "__main__":
    main()
