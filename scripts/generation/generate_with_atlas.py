#!/usr/bin/env python3
"""Generate a robotics world with World Labs Atlas, from prompt to collision mesh.

Runs in two stages, because the second costs more and builds on the first:

    # 1. Image, camera and depth, then views all around. Look at the images.
    python3 scripts/generation/generate_with_atlas.py views domestic_kitchen_robotics
    # 2. Splats, then a mesh and collision boxes for simulation.
    python3 scripts/generation/generate_with_atlas.py world domestic_kitchen_robotics

Stage 2 makes a draft (500 credits, $0.50). Add --refine for the full result
(5,000 credits, $5). The other tasks are billed too; see the Atlas rate card.

Needs ATLAS_API_KEY from https://atlas.worldlabs.ai/developers. Marble keys do
not work. Results go to worlds/atlas/<scenario>/. Operation IDs are saved as
they are submitted, so running a stage again resumes it without paying twice;
--fresh starts over.
"""
import argparse
import fcntl
import json
import os
import sys
import time
import uuid
from pathlib import Path

import numpy as np
import requests

ROOT = Path(__file__).resolve().parents[2]
API = "https://api.atlas.worldlabs.ai/api/v2"
GRID = [1280, 720]
RETRY = {429, 500, 503, 504}


class Rejected(SystemExit):
    """Atlas refused the request, so nothing ran and nothing was charged."""


class Atlas:
    def __init__(self, key, folder, session=None, sleep=time.sleep):
        self.key, self.folder, self.sleep = key, folder, sleep
        self.http = session or requests.Session()
        self.state_path = folder / "operations.json"
        self.state = json.loads(self.state_path.read_text()) if self.state_path.exists() else {}

    def save(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        partial = self.state_path.with_suffix(".tmp")
        partial.write_text(json.dumps(self.state, indent=2))
        partial.replace(self.state_path)

    def forget(self, *steps):
        for step in steps:
            self.state.pop(step, None)
        self.save()

    def call(self, method, path, body=None, headers=None):
        for attempt in range(6):
            try:
                response = self.http.request(method, API + path, json=body, timeout=90,
                                             headers={"WLT-Api-Key": self.key, **(headers or {})})
            except (requests.ConnectionError, requests.Timeout):
                if attempt == 5:
                    raise
                response = None
            if response is not None and response.status_code not in RETRY:
                if not response.ok:
                    raise Rejected(f"Atlas answered HTTP {response.status_code}: {response.text[:500]}")
                return response.json()
            wait = response.headers.get("Retry-After", "") if response is not None else ""
            self.sleep(float(wait) if wait.isdigit() else 2 ** attempt)
        raise SystemExit("Atlas is not accepting requests right now. See https://status.worldlabs.ai")

    def run(self, step, task, request):
        """Submit a task once, wait for it, and return its response."""
        entry = self.state.get(step)
        if entry and entry["request"] != request:
            raise SystemExit(f"'{step}' already ran with different settings. Use --fresh to start over.")
        if not entry:
            # Saved before submitting, so a retry after a crash reuses the key.
            entry = self.state[step] = {"task": task, "key": str(uuid.uuid4()), "request": request}
            self.save()
        if "id" not in entry:
            try:
                entry["id"] = self.call("POST", f"/tasks:{task}", request, {"Idempotency-Key": entry["key"]})["id"]
            except Rejected:
                self.forget(step)
                raise
            self.save()
        print(f"{step}: {task} {entry['id']}")
        while True:
            operation = self.call("POST", f"/operations/{entry['id']}:wait", {"timeoutSecs": 30})
            if operation["done"]:
                break
            self.sleep(3)
        if operation.get("error"):
            self.forget(step)  # the next run submits it again
            raise SystemExit(f"{task} failed: {operation['error'].get('message')}")
        return operation["response"]

    def download(self, asset, name):
        """Save an asset. Atlas URLs carry no file extension, so the caller names it."""
        url = self.call("POST", f"/assets/{asset['assetId']}:createReadUrl", {})["readUrl"]
        # The signed URL carries its own access; never send the API key to it.
        response = self.http.request("GET", url, timeout=120)
        response.raise_for_status()
        path = self.folder / name
        path.write_bytes(response.content)
        return path


def rotate(q, v):
    q, v = np.asarray(q, float), np.asarray(v, float)
    return v + 2 * np.cross(q[:3], np.cross(q[:3], v) + q[3] * v)


def multiply(a, b):
    (ax, ay, az, aw), (bx, by, bz, bw) = a, b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]


def look_around(camera, depth, count=8, reach=0.15):
    """Cameras on a small circle around the first one, each facing outward.

    They stay within a fraction of the scene's depth, so they remain in space
    the first image shows as empty, and no two share a position (Atlas needs
    that to return depth).
    """
    pose = camera["extrinsics"]
    if pose.get("coordinateSystem", "rub") != "rub":
        raise SystemExit("Expected a RUB camera from images2PosedRGBD.")
    cameras = []
    for i in range(count):
        angle = 2 * np.pi * i / count
        turn = [0, float(np.sin(angle / 2)), 0, float(np.cos(angle / 2))]  # about +Y, which is up
        quaternion = multiply(turn, pose["quaternion"])
        ahead = rotate(quaternion, [0, 0, -1]) * [1, 0, 1]
        position = np.asarray(pose["position"]) + ahead / np.linalg.norm(ahead) * depth * reach
        cameras.append({"intrinsics": camera["intrinsics"],
                        "extrinsics": {"position": [round(float(p), 6) for p in position],
                                       "quaternion": [round(float(q), 8) for q in quaternion],
                                       "coordinateSystem": "rub"}})
    return cameras


def median_depth(path):
    import OpenEXR
    with OpenEXR.File(str(path)) as file:
        pixels = np.asarray(next(iter(file.channels().values())).pixels, float)
    pixels = pixels[np.isfinite(pixels) & (pixels > 0)]
    if not pixels.size:
        raise SystemExit("The depth map has no valid pixels; try another --seed.")
    return float(np.median(pixels))


def by_id(frame):
    """The parts of a returned frame that the next task needs, by asset ID."""
    return {"imageAsset": {"assetId": frame["imageAsset"]["assetId"]}, "camera": frame["camera"],
            "depth": {"depthAsset": {"assetId": frame["depth"]["depthAsset"]["assetId"]}}}


def views(atlas, prompt, seed):
    image = atlas.run("image", "atlasTextToImage", {"prompt": prompt, "aspectRatio": "16:9", "seed": seed})
    source = {"imageAsset": {"assetId": image["frames"][0]["imageAsset"]["assetId"]}}
    first = atlas.run("pose", "images2PosedRGBD", {"frames": [source], "targetResolution": GRID})["frames"][0]
    atlas.download(first["imageAsset"], "view_00.jpg")
    depth = median_depth(atlas.download(first["depth"]["depthAsset"], "depth_00.exr"))
    made = atlas.run("views", "atlasGenerate", {
        "contextFrames": [by_id(first)], "targetCameras": look_around(first["camera"], depth), "returnDepth": True})
    for i, frame in enumerate(made["frames"], 1):
        atlas.download(frame["imageAsset"], f"view_{i:02}.jpg")
    frames = [by_id(f) for f in [first, *made["frames"]]]
    path, text = atlas.folder / "frames.json", json.dumps(frames, indent=2)
    if path.exists() and path.read_text() != text:
        # Splats and meshes made from the old views no longer match these cameras.
        for pattern in ("splats_*", "mesh_*", "boxes_*"):
            for old in atlas.folder.glob(pattern):
                old.unlink()
        atlas.forget("splats_draft", "mesh_draft", "splats_refined", "mesh_refined")
    path.write_text(text)
    print(f"\nLook at the view_* images in {atlas.folder}. To drop one that disagrees with\n"
          "the others, pass its number to the next stage, for example: --drop 3 5")


def world(atlas, refine, drop):
    path = atlas.folder / "frames.json"
    if not path.exists():
        raise SystemExit("Run the 'views' stage first.")
    request = {"posedFrames": [f for i, f in enumerate(json.loads(path.read_text())) if i not in drop]}
    if not refine:
        # In the Atlas guide but not yet in its API reference, so sent only when needed.
        request["refine"] = False
    name = "refined" if refine else "draft"
    made = atlas.run(f"splats_{name}", "posedImages2Splats", request)
    splats = max(made["refinedSplats"].items(), key=lambda item: int(item[0]))[1] if refine else made["draftSplat"]
    atlas.download(splats, f"splats_{name}.spz")
    mesh = atlas.run(f"mesh_{name}", "splats2Mesh", {
        "splatAsset": {"assetId": splats["assetId"]}, "textureMode": "vertex_color", "colliderBoxes": {}})
    glb, boxes = atlas.download(mesh["mesh"], f"mesh_{name}.glb"), atlas.download(mesh["colliderBoxes"], f"boxes_{name}.glb")
    print(f"\nNext, build a MuJoCo scene:\n  python3 scripts/sim/build_mujoco_scene.py {glb} --source atlas "
          f"--collider-boxes {boxes} --out worlds/sim/{atlas.folder.name}")


def main():
    scenarios = {s["name"]: s["prompt"] for s in json.loads((ROOT / "prompts/scenarios.json").read_text("utf-8"))}
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=["views", "world"])
    parser.add_argument("scenario", choices=scenarios, metavar="scenario", help="a name from prompts/scenarios.json")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--refine", action="store_true", help="full-quality splats (5,000 credits, about 20 minutes)")
    parser.add_argument("--drop", type=int, nargs="+", default=[], help="view numbers to leave out")
    parser.add_argument("--fresh", action="store_true", help="forget earlier runs of this stage and pay for new ones")
    args = parser.parse_args()
    key = os.getenv("ATLAS_API_KEY")
    if not key:
        sys.exit("Set ATLAS_API_KEY (from https://atlas.worldlabs.ai/developers).")

    folder = ROOT / "worlds" / "atlas" / args.scenario
    folder.mkdir(parents=True, exist_ok=True)
    lock = open(folder / ".lock", "w")  # held until the script exits
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit(f"Another run is already working on {args.scenario}. Wait for it to finish.")

    atlas = Atlas(key, folder)
    if args.fresh:
        name = "refined" if args.refine else "draft"
        atlas.forget(*(["image", "pose", "views"] if args.stage == "views" else [f"splats_{name}", f"mesh_{name}"]))
    if args.stage == "views":
        views(atlas, scenarios[args.scenario], args.seed)
    else:
        world(atlas, args.refine, set(args.drop))


if __name__ == "__main__":
    main()
