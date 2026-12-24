# Run a generated world on an AMD GPU

[MuJoCo Warp](https://rocm.blogs.amd.com/artificial-intelligence/mujoco-warp/README.html) steps thousands of copies of a scene at once on a GPU, which is what reinforcement learning needs. AMD maintains a ROCm port for its Instinct GPUs, and scenes from this repository should load in it without changes.

> **Not yet tested on AMD hardware.** `run_mjwarp.py` has been run on a CPU with the standard MuJoCo Warp packages. The container steps below follow AMD's guide. If you run them, please open an issue with your GPU and the printed speed.

## 1. Build a scene

Use a ready-made one from [`worlds/mujoco/`](../worlds/mujoco), or build your own with the [Quick Start](../README.md#-quick-start).

## 2. Build AMD's container

You need Linux with the AMD GPU driver and Docker.

```bash
git clone https://github.com/AMD-Ecosystem/mujoco_warp.git
cd mujoco_warp
docker build --network=host -f docker/rocm/Dockerfile --target mujocowarp_gfx950 -t mujoco-warp:gfx950 .
```

| GPU | Target |
| --- | --- |
| Instinct MI350X, MI355X | `mujocowarp_gfx950` |
| Instinct MI300X, MI325X | `mujocowarp_gfx942` |

On an MI300X or MI325X, replace `gfx950` with `gfx942` everywhere in both commands, including the image name.

Do not run `pip install -r requirements.txt` inside the container: the `warp-lang` package on PyPI is built for NVIDIA GPUs and would replace AMD's.

## 3. Run it

From the root of this repository:

```bash
docker run --rm -it --device /dev/kfd --device /dev/dri --group-add video --shm-size 16G \
  -v "$PWD":/workspace/output -w /workspace/output mujoco-warp:gfx950 \
  python scripts/sim/run_mjwarp.py worlds/mujoco/laundromat_cloth_folding/scene.xml --worlds 1024 --device cuda:0
```

`cuda:0` is correct: Warp and PyTorch use that name for AMD GPUs too. The script drops test spheres into every copy, then prints the speed and how many the world's collision held.

A finer `--voxel` when building the scene follows the mesh more closely but adds collision boxes, which cost speed and memory.

## 4. Train a robot

- [Reinforcement learning with Warp and MuJoCo Warp](https://rocm.blogs.amd.com/artificial-intelligence/mujoco-warp/README.html): a Unitree Go1 learns to walk across 4,096 simulated copies.
- [Train a walking robot with Genesis](https://rocm.blogs.amd.com/artificial-intelligence/rocm-genesis-quadrants/README.html): the same idea in another simulator. AMD reports about 45 seconds of training on an MI300X.

Both train on flat ground. Replacing it with a scene from this repository is a good next experiment.
