import json

import numpy as np
import OpenEXR
import pytest

import generate_with_atlas as gen

CAMERA = {"intrinsics": {"fx": 900, "fy": 900, "cx": 640, "cy": 360, "width": 1280, "height": 720},
          "extrinsics": {"position": [0, 0, 0], "quaternion": [0, 0, 0, 1], "coordinateSystem": "rub"}}


class FakeAtlas:
    """Answers like the documented API and records every request."""

    def __init__(self, exr):
        self.exr, self.tasks, self.keys, self.fail = exr, [], {}, []

    def request(self, method, url, json=None, headers=None, timeout=None):
        if url.startswith("https://signed.example/"):
            assert not headers, "the API key must not reach signed URLs"
            return Reply(content=self.exr if "depth" in url else b"file")
        assert headers["WLT-Api-Key"] == "secret"
        path = url.removeprefix(gen.API)
        if self.fail:
            return Reply(status=self.fail.pop())
        if path.startswith("/tasks:"):
            key = headers["Idempotency-Key"]
            if key not in self.keys:
                self.keys[key] = f"op_{len(self.tasks)}"
                self.tasks.append((path.removeprefix("/tasks:"), json))
            return Reply({"id": self.keys[key]})
        if path.endswith(":wait"):
            task, request = self.tasks[int(path.split("_")[1].split(":")[0])]
            return Reply({"done": True, "error": None, "response": self.respond(task, request)})
        asset = path.split("/")[2].split(":")[0]
        return Reply({"readUrl": f"https://signed.example/{asset}?sig=1"})

    def respond(self, task, request):
        frame = lambda i, camera: {"imageAsset": {"assetId": f"image{i}"}, "camera": camera,
                                   "depth": {"depthAsset": {"assetId": f"depth{i}"}}}
        if task == "atlasTextToImage":
            return {"frames": [{"imageAsset": {"assetId": "source"}}]}
        if task == "images2PosedRGBD":
            return {"frames": [frame(0, CAMERA)]}
        if task == "atlasGenerate":
            return {"frames": [frame(i, c) for i, c in enumerate(request["targetCameras"], 1)]}
        if task == "posedImages2Splats":
            if request.get("refine", True):
                return {"refinedSplats": {"500000": {"assetId": "small"}, "2000000": {"assetId": "large"}}}
            return {"refinedSplats": {}, "draftSplat": {"assetId": "draft"}}
        return {"mesh": {"assetId": "mesh"}, "colliderBoxes": {"assetId": "boxes"}}


class Reply:
    def __init__(self, body=None, status=200, content=b""):
        self.body, self.status_code, self.content, self.headers = body, status, content, {}
        self.ok, self.text = status < 400, ""

    def json(self):
        return self.body

    def raise_for_status(self):
        assert self.ok


@pytest.fixture
def server(tmp_path):
    path = tmp_path / "d.exr"
    pixels = np.full((4, 4), 2, np.float16)
    pixels[0, 0] = np.nan  # Atlas marks unknown depth this way
    OpenEXR.File({"type": OpenEXR.scanlineimage}, {"Y": pixels}).write(str(path))
    return FakeAtlas(path.read_bytes())


def client(server, tmp_path):
    return gen.Atlas("secret", tmp_path / "scene", session=server, sleep=lambda s: None)


def test_both_stages_and_resuming_without_paying_twice(server, tmp_path):
    for _ in range(2):
        gen.views(client(server, tmp_path), "a kitchen", 7)
        gen.world(client(server, tmp_path), refine=False, drop={2})
    assert [t for t, _ in server.tasks] == ["atlasTextToImage", "images2PosedRGBD", "atlasGenerate",
                                            "posedImages2Splats", "splats2Mesh"]
    saved = {p.name for p in (tmp_path / "scene").iterdir()}
    assert {"view_00.jpg", "view_08.jpg", "depth_00.exr", "splats_draft.spz", "mesh_draft.glb", "boxes_draft.glb"} <= saved
    sent = server.tasks[3][1]
    assert [f["imageAsset"]["assetId"] for f in sent["posedFrames"]] == [f"image{i}" for i in (0, 1, 3, 4, 5, 6, 7, 8)]
    assert sent["refine"] is False
    gen.world(client(server, tmp_path), refine=True, drop=set())
    assert "refine" not in server.tasks[5][1]
    assert server.tasks[6][1]["splatAsset"] == {"assetId": "large"}


def test_retries_reuse_the_idempotency_key(server, tmp_path):
    server.fail = [503, 429]
    atlas = client(server, tmp_path)
    atlas.run("image", "atlasTextToImage", {"prompt": "x"})
    assert len(server.tasks) == 1
    with pytest.raises(SystemExit, match="different settings"):
        atlas.run("image", "atlasTextToImage", {"prompt": "y"})
    assert json.loads(atlas.state_path.read_text())["image"]["id"] == "op_0"


def test_cameras_face_all_ways_from_separate_nearby_positions():
    cameras = gen.look_around(CAMERA, depth=2, count=8)
    positions = np.array([c["extrinsics"]["position"] for c in cameras])
    ahead = np.array([gen.rotate(c["extrinsics"]["quaternion"], [0, 0, -1]) for c in cameras])
    np.testing.assert_allclose(np.linalg.norm(positions, axis=1), 0.3, atol=1e-5)
    np.testing.assert_allclose(positions / 0.3, ahead, atol=1e-5)
    np.testing.assert_allclose(ahead.sum(0), 0, atol=1e-6)
    assert len(np.unique(positions.round(3), axis=0)) == 8


def test_a_rejected_request_can_be_corrected(server, tmp_path):
    atlas = client(server, tmp_path)
    server.fail = [402]
    with pytest.raises(SystemExit, match="402"):
        atlas.run("image", "atlasTextToImage", {"prompt": "x"})
    atlas.run("image", "atlasTextToImage", {"prompt": "y"})
    assert [request for _, request in server.tasks] == [{"prompt": "y"}]


def run_main(monkeypatch, server, root, *arguments):
    monkeypatch.setattr(gen, "ROOT", root)
    monkeypatch.setattr(gen.requests, "Session", lambda: server)
    monkeypatch.setenv("ATLAS_API_KEY", "secret")
    monkeypatch.setattr("sys.argv", ["generate", *arguments])
    gen.main()


def test_fresh_draft_keeps_the_paid_refined_run_until_the_views_change(server, tmp_path, monkeypatch):
    (tmp_path / "prompts").mkdir()
    (tmp_path / "prompts/scenarios.json").write_text('[{"name": "room", "prompt": "a room"}]')
    go = lambda *a: run_main(monkeypatch, server, tmp_path, *a)
    count = lambda: sum(task == "posedImages2Splats" for task, _ in server.tasks)
    go("views", "room")
    go("world", "room", "--refine")
    go("world", "room")
    go("world", "room", "--drop", "3", "--fresh")
    assert count() == 3
    go("world", "room", "--refine")
    assert count() == 3
    folder = tmp_path / "worlds/atlas/room"
    go("views", "room")
    assert (folder / "splats_refined.spz").exists()
    (folder / "frames.json").write_text("[]")  # as if the views had been different
    go("views", "room")
    assert not list(folder.glob("splats_*"))


def test_a_second_run_on_the_same_scene_is_refused(server, tmp_path, monkeypatch):
    import fcntl
    (tmp_path / "prompts").mkdir()
    (tmp_path / "prompts/scenarios.json").write_text('[{"name": "room", "prompt": "a room"}]')
    folder = tmp_path / "worlds/atlas/room"
    folder.mkdir(parents=True)
    with open(folder / ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with pytest.raises(SystemExit, match="Another run"):
            run_main(monkeypatch, server, tmp_path, "views", "room")
    assert not server.tasks
