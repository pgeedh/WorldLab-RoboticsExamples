#!/usr/bin/env python3
"""Check that every Marble world this repo links to can be opened by anyone.

marble.worldlabs.ai answers 200 even for private or missing worlds, so a normal
link checker cannot catch the problem. This asks the endpoint the viewer itself
calls, signed out: 200 = public, 403 = private, 404 = missing.

    python3 scripts/check_links.py          # links in the Markdown files
    python3 scripts/check_links.py --all    # also the IDs in generated_urls.json

Exits 1 if any link in the Markdown files is not public.
"""
import argparse
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
WORLD_LINK = re.compile(r"marble\.worldlabs\.ai/world/([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})")
VIEWER_API = "https://api.worldlabs.ai/api/v1/worlds/{}"
STATUS = {200: "public", 403: "private", 404: "missing"}


def world_ids(text):
    return list(dict.fromkeys(WORLD_LINK.findall(text)))


def access(world_id, get=requests.get):
    try:
        code = get(VIEWER_API.format(world_id), timeout=15).status_code
    except requests.RequestException as error:
        return f"unreachable ({type(error).__name__})"
    return STATUS.get(code, f"HTTP {code}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--all", action="store_true", help="also report the IDs in generated_urls.json")
    args = parser.parse_args()

    docs = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
    linked = {i for doc in docs for i in world_ids(doc.read_text(encoding="utf-8"))}
    recorded = set(world_ids((ROOT / "generated_urls.json").read_text())) if args.all else set()

    ids = sorted(linked | recorded)
    with ThreadPoolExecutor(6) as pool:
        results = dict(zip(ids, pool.map(access, ids)))
    for world_id, status in results.items():
        print(f"{status:12} {'linked' if world_id in linked else 'recorded':9} {world_id}")

    broken = [i for i in linked if results[i] != "public"]
    print(f"\n{len(linked) - len(broken)} of {len(linked)} linked worlds are public")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
