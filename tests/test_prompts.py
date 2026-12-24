import json

from conftest import ROOT


def test_scenarios_tasks_and_thumbnails_line_up():
    names = [s["name"] for s in json.loads((ROOT / "prompts/scenarios.json").read_text("utf-8"))]
    assert len(names) == len(set(names)) == 15
    for name in names:
        assert (ROOT / f"worlds/api_renders/{name}_thumbnail.jpg").exists()
    tasks = json.loads((ROOT / "prompts/core_collection.json").read_text("utf-8"))
    assert {p["environment_ref"] for group in tasks for p in group["prompts"]} <= set(names)
