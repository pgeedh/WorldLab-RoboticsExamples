#!/usr/bin/env python3
"""Turn a World Labs mesh (GLB) into a MuJoCo scene a robot can collide with.

MuJoCo cannot read GLB, and it replaces a colliding mesh with its convex hull,
which would fill a whole room solid. So this writes the mesh as an OBJ for
looks only and builds collision from boxes: either the collider boxes Atlas
returns, or boxes fitted to the mesh surface on a grid.

    # Collider from the Marble API, with the scale stored in its record
    python3 scripts/sim/build_mujoco_scene.py collider.glb --source marble-api \\
        --world-json world.json --out worlds/sim/kitchen
    # Atlas splats2Mesh output
    python3 scripts/sim/build_mujoco_scene.py mesh.glb --source atlas \\
        --collider-boxes boxes.glb --out worlds/sim/kitchen

The output is Z-up, with the floor at z = 0.
"""
import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import trimesh

# Rows are the output x, y, z axes in input coordinates. Both are rotations, so
# nothing gets mirrored. Files served by the Marble API are Y-down (OpenCV);
# Atlas and the Marble app's downloads are Y-up (OpenGL).
AXES = {
    "marble-api": np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]]),
    "marble-app": np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]]),
    "atlas": np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]]),
}


def floor_height(mesh):
    """Lowest height holding a large share of the upward-facing area."""
    up = mesh.face_normals[:, 2] > 0.9
    if not up.any():
        return float(mesh.bounds[0, 2])
    z, area = mesh.triangles_center[up, 2], mesh.area_faces[up]
    bins = max(1, int(np.ceil(np.ptp(z) / 0.05)))
    hist, edges = np.histogram(z, bins=bins, weights=area)
    level = int(np.flatnonzero(hist >= 0.3 * hist.max())[0])
    inside = (z >= edges[level]) & (z <= edges[level + 1])
    return float(np.average(z[inside], weights=area[inside]))


def surface_voxels(mesh, size):
    """Integer grid cells the surface passes through."""
    # Sampling at a third of a cell leaves no gaps a robot could fall through.
    vertices, _ = trimesh.remesh.subdivide_to_size(mesh.vertices, mesh.faces, size / 3, max_iter=20)
    # The cell holding z = 0 reaches only a quarter cell above the floor.
    return np.unique(np.floor((vertices - [0, 0, size / 4]) / size).astype(int), axis=0)


def merge_voxels(cells):
    """Greedily merge cells into (low, high) index boxes, high exclusive."""
    low = cells.min(0)
    grid = np.zeros(cells.max(0) - low + 1, bool)
    grid[tuple((cells - low).T)] = True
    boxes = []
    for start in map(tuple, np.argwhere(grid)):
        if not grid[start]:
            continue
        end = [i + 1 for i in start]
        for axis in range(3):
            while end[axis] < grid.shape[axis]:
                slab = [slice(a, b) for a, b in zip(start, end)]
                slab[axis] = end[axis]
                if not grid[tuple(slab)].all():
                    break
                end[axis] += 1
        grid[tuple(slice(a, b) for a, b in zip(start, end))] = False
        boxes.append((np.array(start) + low, np.array(end) + low))
    return boxes


def grid_boxes(mesh, size):
    for low, high in merge_voxels(surface_voxels(mesh, size)):
        yield (low + high) * size / 2 + [0, 0, size / 4], (high - low) * size / 2, np.eye(3)


def atlas_boxes(path, scale, axes, floor):
    """Boxes from Atlas colliderBoxes: one GLB node per box, all sharing one cube."""
    scene = trimesh.load(path, force="scene")
    for node in scene.graph.nodes_geometry:
        matrix, geometry = scene.graph[node]
        low, high = scene.geometry[geometry].bounds
        linear = matrix[:3, :3]
        stretch = np.linalg.norm(linear, axis=0)
        rotation = axes @ (linear / stretch)
        if np.linalg.det(rotation) < 0:
            rotation[:, 0] *= -1  # a box is symmetric, so this is the same box
        center = axes @ (linear @ ((low + high) / 2) + matrix[:3, 3]) * scale
        yield center - [0, 0, floor], (high - low) / 2 * stretch * scale, rotation


def numbers(values):
    return " ".join(f"{v:.5g}" for v in np.ravel(values))


def write_scene(mesh, boxes, out, floor=True, visual=True):
    out.mkdir(parents=True, exist_ok=True)
    root = ET.Element("mujoco", model=out.name)
    if visual:
        mesh = trimesh.Trimesh(mesh.vertices, mesh.faces, process=False)
        mesh.export(out / "visual.obj", include_normals=False)
        ET.SubElement(ET.SubElement(root, "asset"), "mesh", name="visual", file="visual.obj", inertia="shell")
    world = ET.SubElement(root, "worldbody")
    ET.SubElement(world, "light", pos="0 0 3", dir="0 0 -1")
    if visual:
        ET.SubElement(world, "geom", name="visual", type="mesh", mesh="visual", contype="0",
                      conaffinity="0", group="2", rgba=".75 .75 .78 1")
    if floor:
        ET.SubElement(world, "geom", name="floor", type="plane", size="0 0 1", rgba=".5 .5 .5 0")
    count = 0
    for center, half, rotation in boxes:
        axes = numbers(np.r_[rotation[:, 0], rotation[:, 1]])
        ET.SubElement(world, "geom", type="box", pos=numbers(center), size=numbers(np.maximum(half, 1e-4)),
                      xyaxes=axes, group="3", rgba=".2 .6 .9 .3")
        count += 1
    ET.indent(root)
    ET.ElementTree(root).write(out / "scene.xml")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mesh", type=Path)
    parser.add_argument("--source", choices=AXES, required=True, help="where the file came from; sets the up axis")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--world-json", type=Path, help="record saved by archive_marble.py; gives scale and floor")
    parser.add_argument("--scale", type=float, help="metres per input unit (default: from the record, else 1)")
    parser.add_argument("--voxel", type=float, default=0.1, help="collision grid size in metres (default 0.1)")
    parser.add_argument("--collider-boxes", type=Path, help="Atlas colliderBoxes GLB, used instead of the grid")
    parser.add_argument("--no-floor", action="store_true",
                        help="leave out the plane at z = 0 that covers holes in the mesh; use for sloped ground")
    parser.add_argument("--collision-only", action="store_true", help="leave out the visual mesh, for a small file")
    args = parser.parse_args()

    meta = {}
    if args.world_json:
        assets = json.loads(args.world_json.read_text()).get("assets") or {}
        meta = (assets.get("splats") or {}).get("semantics_metadata") or {}
    scale = args.scale or meta.get("metric_scale_factor") or 1.0
    axes = AXES[args.source]

    mesh = trimesh.load(args.mesh, force="mesh")
    mesh = trimesh.Trimesh(mesh.vertices @ axes.T * scale, mesh.faces)
    offset = meta.get("ground_plane_offset") if args.scale is None else None
    # The record gives the floor's height along input Y, which points down here.
    floor = -offset if offset is not None and args.source == "marble-api" else floor_height(mesh)
    mesh.apply_translation([0, 0, -floor])

    boxes = atlas_boxes(args.collider_boxes, scale, axes, floor) if args.collider_boxes else grid_boxes(mesh, args.voxel)
    count = write_scene(mesh, boxes, args.out, floor=not args.no_floor, visual=not args.collision_only)
    print(f"{args.out / 'scene.xml'}: {count} collision boxes, size {np.ptp(mesh.bounds, axis=0).round(2)} m")
    ground = mesh.face_normals[:, 2] > 0.9
    below = mesh.area_faces[ground & (mesh.triangles_center[:, 2] < -args.voxel)].sum() / max(mesh.area_faces[ground].sum(), 1e-9)
    if below > 0.05 and not args.no_floor:
        print(f"{below:.0%} of the ground lies below the floor plane. If the ground slopes, use --no-floor.")
    if scale == 1.0:
        print("No scale given: check the size above before trusting distances.")


if __name__ == "__main__":
    main()
