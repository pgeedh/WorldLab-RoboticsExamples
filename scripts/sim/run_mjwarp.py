#!/usr/bin/env python3
"""Drop probes into many copies of a scene at once with MuJoCo Warp.

A smoke test for a generated world: does the collision hold, and how fast does
it step on this machine? The same command runs on an AMD Instinct GPU inside
AMD's ROCm container (docs/AMD_ROCM.md) and, slowly, on a CPU.

    python3 scripts/sim/run_mjwarp.py worlds/sim/kitchen/scene.xml --worlds 1024
"""
import argparse
import time

import mujoco
import numpy as np

RADIUS = 0.08


def free_spots(model, data, count, seed=0):
    """Points with open space around them and a surface within 3 m below."""
    boxes = np.flatnonzero(model.geom_type == mujoco.mjtGeom.mjGEOM_BOX)
    low = (data.geom_xpos[boxes] - model.geom_rbound[boxes, None]).min(0)
    high = (data.geom_xpos[boxes] + model.geom_rbound[boxes, None]).max(0)
    groups = np.array([0, 0, 0, 1, 0, 0], np.uint8)
    hit = np.zeros(1, np.int32)
    directions = np.vstack([np.eye(3), -np.eye(3)])
    rng, spots = np.random.default_rng(seed), []
    for _ in range(200 * count):
        point = rng.uniform([low[0], low[1], 0.3], [high[0], high[1], 1.5])
        reach = [mujoco.mj_ray(model, data, point, d, groups, 1, -1, hit) for d in directions]
        # Walls on all four sides keep probes inside the captured area.
        if min(r if r >= 0 else np.inf for r in reach) > 2 * RADIUS and all(r >= 0 for r in reach[:2] + reach[3:5]) \
                and 0 <= reach[5] < 3:
            spots.append(point)
            if len(spots) == count:
                return np.array(spots)
    raise SystemExit(f"Found only {len(spots)} of {count} free spots; try fewer --probes.")


def add_probes(path, count):
    empty = mujoco.MjModel.from_xml_path(path)
    data = mujoco.MjData(empty)
    mujoco.mj_forward(empty, data)
    spec = mujoco.MjSpec.from_file(path)
    for spot in free_spots(empty, data, count):
        body = spec.worldbody.add_body(pos=spot)
        body.add_freejoint()
        # Probes ignore each other, so every contact is with the world.
        body.add_geom(type=mujoco.mjtGeom.mjGEOM_SPHERE, size=[RADIUS, 0, 0], mass=0.5, contype=0,
                      conaffinity=1, condim=6, friction=[1, 0.01, 0.01])
    return spec.compile()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scene")
    parser.add_argument("--worlds", type=int, default=64)
    parser.add_argument("--probes", type=int, default=8)
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--device", help="Warp device, such as cuda:0 (also the name for AMD GPUs) or cpu")
    args = parser.parse_args()

    import mujoco_warp as mjw
    import warp as wp

    model = add_probes(args.scene, args.probes)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    with wp.ScopedDevice(args.device):
        print("device:", wp.get_device())
        warp_model = mjw.put_model(model)
        warp_data = mjw.put_data(model, data, nworld=args.worlds, nconmax=args.probes * 16, njmax=args.probes * 96)
        mjw.step(warp_model, warp_data)  # compiles the kernels
        wp.synchronize()
        start = time.perf_counter()
        for _ in range(args.steps):
            mjw.step(warp_model, warp_data)
        wp.synchronize()
        elapsed = time.perf_counter() - start
        height = warp_data.qpos.numpy().reshape(args.worlds, args.probes, 7)[..., 2]

    held = int((height > -2 * RADIUS).sum())
    print(f"{args.worlds * args.steps / elapsed:,.0f} world-steps/s")
    print(f"{held} of {height.size} probes held by the world's collision")
    return 0 if held == height.size else 1


if __name__ == "__main__":
    raise SystemExit(main())
