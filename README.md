# World Labs Robotics Examples

3D scenes for robot simulation, generated from text with [World Labs](https://github.com/worldlabsai) [Atlas](https://docs.atlas.worldlabs.ai). They load in MuJoCo, and [MuJoCo Warp](docs/AMD_ROCM.md) can run many copies at once on [AMD](https://github.com/AMD) GPUs.

This is Version 2. Version 1 used World Labs Marble, which is being deactivated on January 8, 2027.

## Quick start

```bash
git clone https://github.com/pgeedh/WorldLab-RoboticsExamples.git
cd WorldLab-RoboticsExamples
python3 -m pip install -r requirements.txt
python3 scripts/sim/run_mjwarp.py worlds/mujoco/laundromat_cloth_folding/scene.xml --worlds 4
```

This drops test balls into four copies of the laundromat and reports the simulation speed. It needs Python 3.10 or newer, but no GPU or API key.

## Scenes

Each scene has a suggested robot task. MuJoCo files are in [`worlds/mujoco`](worlds/mujoco) for every scene except the holiday rental.

### Workshop (Humanoid Tool Use)

Take the hammer from the pegboard and put it in the open drawer of the red tool cabinet.

![Workshop (Humanoid Tool Use)](worlds/api_renders/humanoid_workshop_tool_use_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=humanoid_workshop_tool_use)

### Laundromat (Cloth Folding)

Pick one towel from the pile, fold it in quarters and stack it on the folded shirts.

![Laundromat (Cloth Folding)](worlds/api_renders/laundromat_cloth_folding_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=laundromat_cloth_folding)

### Greenhouse (Harvesting)

Find the ripe red tomatoes, pick them without bruising and place them in a crate. Leave the green ones.

![Greenhouse (Harvesting)](worlds/api_renders/greenhouse_tomato_harvest_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=greenhouse_tomato_harvest)

### Parcel Depot (Bin Picking)

Empty the wire bin: boxes go on the conveyor, soft mailers go in a blue tote.

![Parcel Depot (Bin Picking)](worlds/api_renders/parcel_sorting_bin_picking_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=parcel_sorting_bin_picking)

### Laboratory (Bench Automation)

Move one capped tube from the rack on the left bench to the centrifuge and close the lid.

![Laboratory (Bench Automation)](worlds/api_renders/laboratory_bench_automation_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=laboratory_bench_automation)

### Restaurant Kitchen (Dishwashing)

Load the stacked plates into the open dishwasher without touching the glasses.

![Restaurant Kitchen (Dishwashing)](worlds/api_renders/commercial_kitchen_dishwashing_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=commercial_kitchen_dishwashing)

### Home Kitchen (Manipulation)

Pick up the glass bowl from the island without disturbing the plates.

![Home Kitchen (Manipulation)](worlds/api_renders/domestic_kitchen_robotics_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=domestic_kitchen_robotics)

### Cluttered Bedroom (Laundry Sorting)

Lift the red t-shirt from the tangled pile and put it in the hamper.

![Cluttered Bedroom (Laundry Sorting)](worlds/api_renders/cluttered_bedroom_manipulation_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=cluttered_bedroom_manipulation)

### Holiday Rental (Housekeeping)

Clear the cans and pizza boxes, and leave the laptop, keys and suitcase alone.

![Holiday Rental (Housekeeping)](worlds/api_renders/messy_airbnb_living_room_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=messy_airbnb_living_room)

### Electronics Bench (Inspection)

Move the camera to the circuit board and check its solder joints for defects.

![Electronics Bench (Inspection)](worlds/api_renders/electronic_assembly_line_pcb_thumbnail.jpg)

[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=electronic_assembly_line_pcb)

## Generate a scene

Create an [Atlas API key](https://atlas.worldlabs.ai/developers) and pick a prompt from [`prompts/scenarios.json`](prompts/scenarios.json). Both steps use paid credits.

```bash
export ATLAS_API_KEY=...
python3 scripts/generation/generate_with_atlas.py views hospital_corridor_medic
python3 scripts/generation/generate_with_atlas.py world hospital_corridor_medic
```

The first command saves images of the scene for you to check. The second builds the 3D scene and prints the command that converts it for MuJoCo.

## Guides

- [Use a scene in MuJoCo or Isaac Sim](docs/SIMULATION_INTEGRATION.md)
- [Run on AMD Instinct GPUs with ROCm](docs/AMD_ROCM.md) (not yet tested on AMD hardware)
- [Publish scenes in the 3D viewer](docs/PUBLIC_VIEWER.md)
- [Save your Marble worlds before the shutdown](docs/MARBLE_SHUTDOWN.md)

## Contributing

Add a prompt to `prompts/scenarios.json` and a robot task to `prompts/core_collection.json`, run `python3 -m pytest`, and open a pull request.

## License

[MIT](LICENSE). Made by [Pruthvi Geedh](https://github.com/pgeedh). Not affiliated with AMD or World Labs.
