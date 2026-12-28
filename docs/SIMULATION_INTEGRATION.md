# Simulation guide

## Before you import: axes and scale

| Where the file came from | Up axis | Scale |
| --- | --- | --- |
| Marble API (`cdn.marble.worldlabs.ai`) | −Y (Y points down) | Multiply by `metric_scale_factor` from the world's record |
| Marble app download, since December 2025 | +Y | Roughly metres |
| Atlas | +Y | Not guaranteed to be metres; measure a known object |

MuJoCo and Isaac Sim use +Z as up. `build_mujoco_scene.py` handles the axes through `--source`.

## Ready-made scenes

[`worlds/mujoco/`](../worlds/mujoco) has ready-made MuJoCo scenes for nine Atlas worlds, with collision only to keep the files small. No key or conversion is needed:

```bash
python3 scripts/sim/run_mjwarp.py worlds/mujoco/laundromat_cloth_folding/scene.xml --worlds 4
```

To look at one, run `python3 -m mujoco.viewer --mjcf=worlds/mujoco/laundromat_cloth_folding/scene.xml` and press `3` to show the collision boxes. For the realistic look, open the same scene in the [3D viewer](PUBLIC_VIEWER.md).

## MuJoCo

MuJoCo cannot load GLB files. It also replaces every colliding mesh with its convex hull, so a room becomes one solid block. The converter keeps the mesh for looks and builds collision from boxes:

```bash
# No key needed: an example mesh published by World Labs
mkdir -p worlds/sim
curl -L --output-dir worlds/sim -O https://wlt-ai-cdn.art/example_exports/rustic_kitchen_with_natural_light/rustic_kitchen_with_natural_light_collider.glb
python3 scripts/sim/build_mujoco_scene.py worlds/sim/rustic_kitchen_with_natural_light_collider.glb \
  --source marble-api --out worlds/sim/kitchen

# Marble, with the record saved by archive_marble.py
python3 scripts/sim/build_mujoco_scene.py worlds/archive/hospital_corridor_medic/collider.glb \
  --source marble-api --world-json worlds/archive/hospital_corridor_medic/world.json --out worlds/sim/hospital

# Atlas, with the collision boxes it returns
python3 scripts/sim/build_mujoco_scene.py worlds/atlas/domestic_kitchen_robotics/mesh_draft.glb --source atlas \
  --collider-boxes worlds/atlas/domestic_kitchen_robotics/boxes_draft.glb --out worlds/sim/domestic_kitchen
```

![The example mesh in MuJoCo on the left, and the collision boxes built from it on the right](mujoco_kitchen.png)

- **Precision:** without Atlas boxes, collision is a grid of 10 cm cells, so surfaces can sit up to 10 cm proud of the mesh. That suits navigation. For grasping, use a smaller `--voxel` and add the objects you want to pick up as separate bodies.
- **Holes:** generated meshes are not watertight. A floor plane at z = 0 stops robots falling through; use `--no-floor` for sloped ground.
- **Scale:** if you have no record, check the printed size and correct it with `--scale`.

Add a robot in Python. Attaching keeps its own mesh folder and angle units, which `<include>` does not:

```python
import mujoco

scene = mujoco.MjSpec.from_file("worlds/mujoco/laundromat_cloth_folding/scene.xml")
robot = mujoco.MjSpec.from_file("robot.xml")
scene.attach(robot, prefix="robot_", frame=scene.worldbody.add_frame(pos=[0, 0, 0]))
model = scene.compile()
```

To run many copies on a GPU, see [AMD_ROCM.md](AMD_ROCM.md).

## NVIDIA Isaac Sim

Neither Marble nor Atlas exports USD directly.

1. Import the GLB with **File > Import**. Isaac Sim converts it to USD.
2. Correct the up axis and scale using the table above.
3. Select the mesh and add a **Collider** from **Add > Physics**. For a static room, choose the **Triangle Mesh** approximation, because a convex hull would fill the room.
4. Add a robot and move it onto the floor.

The [Medium tutorial](https://medium.com/@geedhpruthvi/from-imagination-to-simulation-a-complete-guide-to-importing-world-labs-marble-models-into-nvidia-69dde0ed5d6e) shows the process with screenshots, using Marble.
