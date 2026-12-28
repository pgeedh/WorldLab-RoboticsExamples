import json
import shutil

import publish_scenes
from conftest import ROOT


def test_publish_adds_scenes_and_readme_links(tmp_path):
    for path in ["README.md", "prompts/scenarios.json", "docs/viewer/scenes.json"]:
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, tmp_path / path)
    names = [s["name"] for s in json.loads((ROOT / "prompts/scenarios.json").read_text("utf-8"))]
    for name in names:
        folder = tmp_path / "worlds/archive" / name
        folder.mkdir(parents=True)
        (folder / "splats_500k.spz").write_bytes(b"marble")
    atlas = tmp_path / "worlds/atlas" / names[1]
    atlas.mkdir(parents=True)
    (atlas / "splats_draft.spz").write_bytes(b"atlas")

    pose = {"position": [0, 1.5, 0], "quaternion": [0, 0, 0, 1]}
    (atlas / "frames.json").write_text(json.dumps([{"camera": {"extrinsics": pose}}]))

    before = (tmp_path / "README.md").read_text("utf-8")
    assert len(publish_scenes.publish(tmp_path, dry_run=True)) == len(names)
    assert (tmp_path / "README.md").read_text("utf-8") == before

    for _ in range(2):  # running again changes nothing
        publish_scenes.publish(tmp_path)
        text = (tmp_path / "README.md").read_text("utf-8")
        shown = [n for n in names if f"{n}_thumbnail.jpg" in before]
        assert shown and [text.count(f"?scene={n})") for n in shown] == [1] * len(shown)
        scenes = {s["name"]: s for s in json.loads((tmp_path / "docs/viewer/scenes.json").read_text("utf-8"))}
        assert scenes[names[0]]["source"] == "marble" and scenes[names[1]]["source"] == "atlas"
        assert scenes[names[1]]["camera"] == pose and "camera" not in scenes[names[0]]
        assert (tmp_path / "docs/viewer" / scenes[names[1]]["file"]).read_bytes() == b"atlas"
