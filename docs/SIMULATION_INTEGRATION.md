# Simulation guide

## Before you import: axes and scale

| Where the file came from | Up axis | Scale |
| --- | --- | --- |
| Marble API (`cdn.marble.worldlabs.ai`) | −Y (Y points down) | Multiply by `metric_scale_factor` from the world's record |
| Marble app download, since December 2025 | +Y | Roughly metres |
| Atlas | +Y | Not guaranteed to be metres; measure a known object |

MuJoCo and Isaac Sim use +Z as up. `build_mujoco_scene.py` handles the axes through `--source`.

## MuJoCo

MuJoCo cannot load GLB files. It also replaces every colliding mesh with its convex hull, so a room becomes one solid block. The converter keeps the mesh for looks and builds collision from boxes:

```bash
# Marble, with the record saved by archive_marble.py
python3 scripts/sim/build_mujoco_scene.py worlds/archive/hospital_corridor_medic/collider.glb \
  --source marble-api --world-json worlds/archive/hospital_corridor_medic/world.json --out worlds/sim/hospital

# Atlas, with the collision boxes it returns
python3 scripts/sim/build_mujoco_scene.py mesh.glb --source atlas --collider-boxes boxes.glb --out worlds/sim/kitchen
```

- **Precision:** without Atlas boxes, collision is a grid of 10 cm cells, so surfaces can sit up to 10 cm proud of the mesh. That suits navigation. For grasping, use a smaller `--voxel` and add the objects you want to pick up as separate bodies.
- **Holes:** generated meshes are not watertight. A floor plane at z = 0 stops robots falling through; use `--no-floor` for sloped ground.
- **Scale:** if you have no record, check the printed size and correct it with `--scale`.

Add a robot by including both files in one scene:

```xml
<mujoco>
  <include file="scene.xml"/>
  <include file="robot.xml"/>
</mujoco>
```

To run many copies on a GPU, see [AMD_ROCM.md](AMD_ROCM.md).

## NVIDIA Isaac Sim

Neither Marble nor Atlas exports USD directly.

1. Import the GLB with **File > Import**. Isaac Sim converts it to USD.
2. Correct the up axis and scale using the table above.
3. Select the mesh and add a **Collider** from **Add > Physics**. For a static room, choose the **Triangle Mesh** approximation, because a convex hull would fill the room.
4. Add a robot and move it onto the floor.

The [Medium tutorial](https://medium.com/@geedhpruthvi/from-imagination-to-simulation-a-complete-guide-to-importing-world-labs-marble-models-into-nvidia-69dde0ed5d6e) shows the process with screenshots, using Marble.
