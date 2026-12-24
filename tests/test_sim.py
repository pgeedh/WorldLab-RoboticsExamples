import sys

import mujoco
import numpy as np
import pytest
import trimesh

import build_mujoco_scene as build


def room(up):
    """A 4 x 3 x 2 m room, 1 m of it below the origin, with +Y or -Y up."""
    mesh = trimesh.creation.box([4, 2, 3])
    mesh.invert()  # faces point into the room
    return mesh if up > 0 else trimesh.Trimesh(mesh.vertices * [1, -1, -1], mesh.faces)


def load(tmp_path, monkeypatch, mesh, source, *options):
    mesh.export(tmp_path / "in.glb")
    monkeypatch.setattr(sys, "argv", ["build", str(tmp_path / "in.glb"), "--source", source,
                                      "--out", str(tmp_path / "out"), *options])
    build.main()
    return tmp_path / "out/scene.xml"


@pytest.mark.parametrize("source, up", [("marble-api", -1), ("marble-app", 1), ("atlas", 1)])
def test_a_ball_rests_on_the_floor_inside_the_room(tmp_path, monkeypatch, source, up):
    spec = mujoco.MjSpec.from_file(str(load(tmp_path, monkeypatch, room(up), source, "--no-floor")))
    ball = spec.worldbody.add_body(pos=[0.5, 0.5, 1])
    ball.add_freejoint()
    ball.add_geom(type=mujoco.mjtGeom.mjGEOM_SPHERE, size=[0.1, 0, 0])
    model = spec.compile()
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    assert data.ncon == 0  # the room is hollow
    mujoco.mj_step(model, data, 1000)
    assert 0.09 < data.qpos[2] < 0.1 + 0.1 / 4 + 0.01  # at most a quarter cell high


def test_scale_and_floor_come_from_the_marble_record(tmp_path, monkeypatch):
    record = tmp_path / "world.json"
    record.write_text('{"assets":{"splats":{"semantics_metadata":{"metric_scale_factor":2,"ground_plane_offset":2}}}}')
    load(tmp_path, monkeypatch, room(-1), "marble-api", "--world-json", str(record))
    bounds = trimesh.load(tmp_path / "out/visual.obj", force="mesh").bounds
    np.testing.assert_allclose(bounds, [[-4, -3, 0], [4, 3, 4]], atol=1e-5)


def test_atlas_boxes_keep_position_size_and_turn(tmp_path):
    cube, scene = trimesh.creation.box([1, 1, 1]), trimesh.Scene()
    turn = trimesh.transformations.rotation_matrix(0.5, [0, 1, 0])
    matrix = trimesh.transformations.translation_matrix([1, 2, 3]) @ turn @ np.diag([2, 4, 6, 1])
    scene.add_geometry(cube, transform=matrix)
    scene.export(tmp_path / "boxes.glb")
    (center, half, rotation), = build.atlas_boxes(tmp_path / "boxes.glb", 1, build.AXES["atlas"], 0.5)
    corners = np.array([center + rotation @ (half * s) for s in np.array(np.meshgrid(*[[-1, 1]] * 3)).T.reshape(-1, 3)])
    expected = trimesh.transform_points(cube.vertices, matrix) @ build.AXES["atlas"].T - [0, 0, 0.5]
    np.testing.assert_allclose(np.sort(corners.sum(1)), np.sort(expected.sum(1)), atol=1e-6)
    np.testing.assert_allclose(corners.min(0), expected.min(0), atol=1e-6)
    np.testing.assert_allclose(corners.max(0), expected.max(0), atol=1e-6)


def test_merged_boxes_cover_exactly_the_cells():
    cells = np.unique(np.random.default_rng(0).integers(-4, 4, (200, 3)), axis=0)
    covered = [c for low, high in build.merge_voxels(cells) for c in np.ndindex(*(high - low)) for c in [tuple(low + c)]]
    assert sorted(covered) == sorted(map(tuple, cells))
