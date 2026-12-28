import json
from types import SimpleNamespace

import pytest

import archive_marble
import check_links

ID = "dd1ffaee-f8d5-4632-870e-c37e40d44237"


def test_link_status_comes_from_the_viewer_api():
    assert check_links.world_ids(f"[a](https://marble.worldlabs.ai/world/{ID}?mode=view) {ID}") == [ID]
    for code, status in {200: "public", 403: "private", 404: "missing", 500: "HTTP 500"}.items():
        assert check_links.access(ID, get=lambda *a, **k: SimpleNamespace(status_code=code)) == status


def test_archive_saves_files_without_sending_the_key_to_the_cdn(tmp_path, monkeypatch):
    world = {"world_id": ID, "assets": {
        "mesh": {"collider_mesh_url": "https://cdn.example/c.glb", "hq_mesh_url": None},
        "splats": {"spz_urls": {"500k": "https://cdn.example/s.spz"}}}}
    calls = []

    class Response:
        def raise_for_status(self): pass
        def json(self): return world
        def iter_content(self, size): yield b"data"
        def __enter__(self): return self
        def __exit__(self, *error): pass

    def get(url, **options):
        calls.append((url, "headers" in options))
        return Response()

    monkeypatch.setattr(archive_marble.requests, "get", get)
    for _ in range(2):  # the second run must not download again
        assert archive_marble.archive("w", ID, "secret", tmp_path, False) == ["collider", "splats_500k"]
    assert (tmp_path / "w/collider.glb").read_bytes() == b"data"
    assert json.loads((tmp_path / "w/world.json").read_text()) == world
    assert [c for c in calls if "cdn" in c[0]] == [("https://cdn.example/c.glb", False), ("https://cdn.example/s.spz", False)]


def test_one_dead_link_does_not_stop_the_other_files(tmp_path, monkeypatch):
    world = {"assets": {"thumbnail_url": "https://cdn.example/dead.jpg", "mesh": {"collider_mesh_url": "https://cdn.example/c.glb"}}}

    def download(url, target):
        if "dead" in url:
            raise archive_marble.requests.HTTPError("404")
        target.write_bytes(b"data")

    record = SimpleNamespace(raise_for_status=lambda: None, json=lambda: world)
    monkeypatch.setattr(archive_marble.requests, "get", lambda *a, **k: record)
    monkeypatch.setattr(archive_marble, "download", download)
    with pytest.raises(OSError, match="thumbnail"):
        archive_marble.archive("w", ID, "secret", tmp_path, False)
    assert (tmp_path / "w/collider.glb").exists()
