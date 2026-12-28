# World Labs Robotics Examples

Realistic 3D scenes for robot simulation, generated from text with [World Labs](https://github.com/worldlabsai) [Atlas](https://docs.atlas.worldlabs.ai) and ready for physics in MuJoCo, including on [AMD](https://github.com/AMD) GPUs.

**[Explore the scenes in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/)**

## How it works

```mermaid
flowchart LR
    prompt["Text<br>prompt"] --> image
    subgraph atlas ["World Labs Atlas"]
        image["Image"] --> views["Views all<br>around"] --> scene["3D<br>scene"]
    end
    scene --> viewer["Web<br>viewer"]
    scene --> mujoco["MuJoCo<br>physics"] --> amd["Many copies<br>on AMD GPU"]
```

1. **Atlas** draws the scene from a prompt, looks around it, and rebuilds it in 3D.
2. **The viewer** shows that 3D scene in a browser.
3. **MuJoCo** gets the scene's collision boxes, so robots can touch things.
4. **MuJoCo Warp** runs many copies at once, on a CPU or an AMD GPU.

## Scenes

Click a picture to walk through the scene. The text is a suggested robot task.

<!-- scenes -->
<table>
<tr>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=domestic_kitchen_robotics"><img src="worlds/api_renders/domestic_kitchen_robotics_thumbnail.jpg" alt="Home kitchen"></a><br><b>Home kitchen</b><br>Pick up the glass bowl without disturbing the plates.</td>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=cluttered_bedroom_manipulation"><img src="worlds/api_renders/cluttered_bedroom_manipulation_thumbnail.jpg" alt="Bedroom"></a><br><b>Bedroom</b><br>Pull the red t-shirt from the pile and put it in the hamper.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=messy_airbnb_living_room"><img src="worlds/api_renders/messy_airbnb_living_room_thumbnail.jpg" alt="Holiday rental"></a><br><b>Holiday rental</b><br>Clear the cans and pizza boxes, but leave the laptop and keys.</td>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=electronic_assembly_line_pcb"><img src="worlds/api_renders/electronic_assembly_line_pcb_thumbnail.jpg" alt="Electronics bench"></a><br><b>Electronics bench</b><br>Inspect the circuit board's solder joints for defects.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=humanoid_workshop_tool_use"><img src="worlds/api_renders/humanoid_workshop_tool_use_thumbnail.jpg" alt="Workshop"></a><br><b>Workshop</b><br>Put the hammer in the open drawer of the red cabinet.</td>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=laundromat_cloth_folding"><img src="worlds/api_renders/laundromat_cloth_folding_thumbnail.jpg" alt="Laundromat"></a><br><b>Laundromat</b><br>Fold a towel in quarters and stack it with the shirts.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=greenhouse_tomato_harvest"><img src="worlds/api_renders/greenhouse_tomato_harvest_thumbnail.jpg" alt="Greenhouse"></a><br><b>Greenhouse</b><br>Pick the ripe tomatoes and leave the green ones.</td>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=parcel_sorting_bin_picking"><img src="worlds/api_renders/parcel_sorting_bin_picking_thumbnail.jpg" alt="Parcel depot"></a><br><b>Parcel depot</b><br>Put boxes on the conveyor and soft mailers in a tote.</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=laboratory_bench_automation"><img src="worlds/api_renders/laboratory_bench_automation_thumbnail.jpg" alt="Laboratory"></a><br><b>Laboratory</b><br>Move a capped tube from the rack to the centrifuge.</td>
<td width="50%" valign="top"><a href="https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=commercial_kitchen_dishwashing"><img src="worlds/api_renders/commercial_kitchen_dishwashing_thumbnail.jpg" alt="Restaurant kitchen"></a><br><b>Restaurant kitchen</b><br>Load the plates into the dishwasher, not the glasses.</td>
</tr>
</table>
<!-- /scenes -->

MuJoCo files are in [`worlds/mujoco`](worlds/mujoco) for every scene except the holiday rental.

## Run a simulation

You need Python 3.10 or newer, but no GPU or API key.

```bash
git clone https://github.com/pgeedh/WorldLab-RoboticsExamples.git
cd WorldLab-RoboticsExamples
python3 -m pip install -r requirements.txt
python3 scripts/sim/run_mjwarp.py worlds/mujoco/laundromat_cloth_folding/scene.xml --worlds 4
```

This drops test balls into four copies of the laundromat and reports the simulation speed.

## Generate a scene

Create an [Atlas API key](https://atlas.worldlabs.ai/developers) and pick a prompt from [`prompts/scenarios.json`](prompts/scenarios.json). Both steps use paid credits.

```bash
export ATLAS_API_KEY=...
python3 scripts/generation/generate_with_atlas.py views hospital_corridor_medic
python3 scripts/generation/generate_with_atlas.py world hospital_corridor_medic
```

The first command saves images of the scene for you to check. The second builds the 3D scene and prints the command that converts it for MuJoCo.

## Guides

- [Add a robot in MuJoCo, or import into Isaac Sim](docs/SIMULATION_INTEGRATION.md)
- [Run on AMD Instinct GPUs with ROCm](docs/AMD_ROCM.md) (not yet tested on AMD hardware)
- [Publish scenes in the 3D viewer](docs/PUBLIC_VIEWER.md)
- [Save your Marble worlds before January 8, 2027](docs/MARBLE_SHUTDOWN.md): Version 1 used World Labs Marble, which is being deactivated

## Contributing

Add a prompt and a robot task to [`prompts/scenarios.json`](prompts/scenarios.json), run `python3 -m pytest`, and open a pull request.

## License

[MIT + No Capture 1.1](LICENSE) (`LicenseRef-MITNC-1.1`, source-available). It has MIT-style terms but excludes the AI companies described in Section 2. Made by [Pruthvi Geedh](https://github.com/pgeedh). Not affiliated with AMD or World Labs.
