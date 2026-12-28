#!/usr/bin/env python3
"""Put your saved worlds in the public 3D viewer (docs/viewer).

    python3 scripts/publish_scenes.py --dry-run   # list what would be published
    python3 scripts/publish_scenes.py

Takes Gaussian splats from worlds/archive/ (Marble, saved by archive_marble.py)
and worlds/atlas/ (made by generate_with_atlas.py), copies them into the viewer
and rebuilds the picture table in the README. Atlas replaces Marble where both exist.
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


def gallery(scenarios):
    """A two-column table of pictures, each linked to its scene in the viewer."""
    cells = [f'<td width="50%" valign="top"><a href="{SITE}?scene={s["name"]}"><img src="worlds/api_renders/{s["name"]}_thumbnail.jpg" '
             f'alt="{s["title"]}"></a><br><b>{s["title"]}</b><br>{s["task"]}</td>' for s in scenarios]
    rows = ["<tr>\n" + "\n".join(cells[i:i + 2]) + "\n</tr>" for i in range(0, len(cells), 2)]
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def publish(root, dry_run=False):
    viewer, readme = root / "docs/viewer", root / "README.md"
    scenes = {s["name"]: s for s in json.loads((viewer / "scenes.json").read_text("utf-8"))}
    scenarios = json.loads((root / "prompts/scenarios.json").read_text("utf-8"))
    done = []
    for scenario in scenarios:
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
        scenes[name] = {"name": name, "title": scenario["title"],
                        "file": f"scenes/{name}.spz", "source": model.lower(),
                        "credit": f"Made with World Labs {model}."}
        frames = path.with_name("frames.json")
        if model == "Atlas" and frames.exists():
            pose = json.loads(frames.read_text())[0]["camera"]["extrinsics"]
            scenes[name]["camera"] = {"position": pose["position"], "quaternion": pose["quaternion"]}
        picture = path.with_name("view_00.jpg")
        if model == "Atlas" and picture.exists():
            shutil.copyfile(picture, root / f"worlds/api_renders/{name}_thumbnail.jpg")
    if done and not dry_run:
        # Your own scenes come first, so one of them opens by default.
        ordered = sorted(scenes.values(), key=lambda s: s["file"].startswith("http"))
        (viewer / "scenes.json").write_text(json.dumps(ordered, indent=2) + "\n", "utf-8")
        table = gallery([s for s in scenarios if s["name"] in scenes])
        text = re.sub(r"(<!-- scenes -->\n).*?(<!-- /scenes -->)", lambda m: f"{m[1]}{table}\n{m[2]}",
                      readme.read_text("utf-8"), flags=re.S)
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
