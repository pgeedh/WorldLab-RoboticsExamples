#!/usr/bin/env python3
"""Put your saved worlds in the public 3D viewer (docs/viewer).

    python3 scripts/publish_scenes.py --dry-run   # list what would be published
    python3 scripts/publish_scenes.py

Takes Gaussian splats from worlds/archive/ (Marble, saved by archive_marble.py)
and worlds/atlas/ (made by generate_with_atlas.py), copies them into the viewer
and links each scene from the README. Atlas replaces Marble where both exist.
Nothing is online until you commit and push. See docs/PUBLIC_VIEWER.md.
"""
import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/"
# Best file for the web first: Marble's 500k splats are about 8 MB, full size about 30 MB.
CHOICES = [("atlas", "Atlas", ["splats_refined.spz", "splats_draft.spz"]),
           ("archive", "Marble", ["splats_500k.spz", "splats_full_res.spz", "splats_100k.spz"])]
LIMIT = 95e6  # GitHub refuses files over 100 MB


def find_splats(root, name):
    for folder, model, files in CHOICES:
        for file in files:
            path = root / "worlds" / folder / name / file
            if path.exists() and path.stat().st_size < LIMIT:
                return path, model
    return None


def link_readme(text, name):
    """Add or refresh the 3D link under a scenario's image."""
    link = f"[Open in 3D]({SITE}?scene={name})\n"
    pattern = rf"(!\[[^\]]*\]\(worlds/api_renders/{name}_thumbnail\.jpg\)\n)(?:\n?\[Open in 3D\].*\n)?"
    return re.sub(pattern, lambda match: match[1] + "\n" + link, text)


def publish(root, dry_run=False):
    viewer, readme = root / "docs/viewer", root / "README.md"
    scenes = {s["name"]: s for s in json.loads((viewer / "scenes.json").read_text("utf-8"))}
    text, done = readme.read_text("utf-8"), []
    for scenario in json.loads((root / "prompts/scenarios.json").read_text("utf-8")):
        name = scenario["name"]
        found = find_splats(root, name)
        if not found:
            continue
        path, model = found
        done.append((name, model, path.stat().st_size))
        if dry_run:
            continue
        (viewer / "scenes").mkdir(exist_ok=True)
        shutil.copyfile(path, viewer / "scenes" / f"{name}.spz")
        scenes[name] = {"name": name, "title": name.replace("_", " ").capitalize().replace(" pcb", " PCB"),
                        "file": f"scenes/{name}.spz", "source": model.lower(),
                        "credit": f"Made with World Labs {model}."}
        frames = path.with_name("frames.json")
        if model == "Atlas" and frames.exists():
            pose = json.loads(frames.read_text())[0]["camera"]["extrinsics"]
            scenes[name]["camera"] = {"position": pose["position"], "quaternion": pose["quaternion"]}
        text = link_readme(text, name)
    if done and not dry_run:
        # Your own scenes come first, so one of them opens by default.
        ordered = sorted(scenes.values(), key=lambda s: s["file"].startswith("http"))
        (viewer / "scenes.json").write_text(json.dumps(ordered, indent=2) + "\n", "utf-8")
        readme.write_text(text, "utf-8")
    return done


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    done = publish(ROOT, args.dry_run)
    for name, model, size in done:
        print(f"{size / 1e6:6.1f} MB  {model:6}  {name}")
    print(f"{len(done)} scenes {'ready to publish' if args.dry_run else 'added to docs/viewer'}")
    if not done:
        print("Nothing saved yet. Run archive_marble.py or generate_with_atlas.py first.")


if __name__ == "__main__":
    main()
