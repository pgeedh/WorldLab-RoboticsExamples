#!/usr/bin/env python3
"""Save this repo's Marble worlds before Marble shuts down on January 8, 2027.

Needs WLT_API_KEY for the account that owns the worlds. For every ID in
generated_urls.json it saves the splats, collider mesh, panorama, thumbnail and
the full API record (which holds the metric scale and the direct file links).

    python3 scripts/archive_marble.py             # download everything
    python3 scripts/archive_marble.py --records   # only the API records

It only reads: it never starts a paid export. Files already saved are skipped,
so it is safe to run again. See docs/MARBLE_SHUTDOWN.md.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.worldlabs.ai/marble/v1/worlds/{}"


def asset_urls(world):
    """Map a short file stem to its URL for every asset the world has."""
    assets = world.get("assets") or {}
    mesh = assets.get("mesh") or {}
    found = {
        "thumbnail": assets.get("thumbnail_url"),
        "pano": (assets.get("imagery") or {}).get("pano_url"),
        "collider": mesh.get("collider_mesh_url"),
        "mesh_textured": mesh.get("hq_mesh_url"),
        "mesh_vertex_color": mesh.get("full_res_mesh_url"),
    }
    for size, url in ((assets.get("splats") or {}).get("spz_urls") or {}).items():
        found[f"splats_{size}"] = url
    return {stem: url for stem, url in found.items() if url}


def download(url, target):
    if target.exists():
        return "kept"
    partial = target.with_name(target.name + ".part")
    # The CDN links are pre-authorised; never send the API key to them.
    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with open(partial, "wb") as file:
            for chunk in response.iter_content(1 << 20):
                file.write(chunk)
    partial.replace(target)
    return "saved"


def archive(name, world_id, key, out, records_only):
    response = requests.get(API.format(world_id), headers={"WLT-Api-Key": key}, timeout=30)
    response.raise_for_status()
    world = response.json()
    world = world.get("world", world)
    folder = out / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "world.json").write_text(json.dumps(world, indent=2))
    urls = asset_urls(world)
    failed = []
    for stem, url in {} if records_only else urls.items():
        try:
            download(url, folder / (stem + (Path(urlparse(url).path).suffix or ".bin")))
        except (requests.RequestException, OSError) as error:
            failed.append(f"{stem} ({error})")
    if failed:
        raise OSError("could not save " + ", ".join(failed) + "; run again to retry")
    return sorted(urls)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=ROOT / "worlds" / "archive")
    parser.add_argument("--records", action="store_true", help="save only the API records, not the files")
    args = parser.parse_args()
    key = os.getenv("WLT_API_KEY")
    if not key:
        sys.exit("Set WLT_API_KEY to the key of the account that owns the worlds.")

    worlds = {n: u.rsplit("/", 1)[-1] for n, u in json.loads((ROOT / "generated_urls.json").read_text()).items()}
    failed = 0
    with ThreadPoolExecutor(4) as pool:
        jobs = {n: pool.submit(archive, n, i, key, args.out, args.records) for n, i in worlds.items()}
        for name, job in jobs.items():
            try:
                print(f"ok      {name}: {', '.join(job.result()) or 'no assets'}")
            except (requests.RequestException, OSError, ValueError) as error:
                failed += 1
                print(f"FAILED  {name}: {error}")
    print(f"\n{len(worlds) - failed} of {len(worlds)} worlds archived in {args.out}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
