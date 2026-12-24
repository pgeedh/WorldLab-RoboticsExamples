<div align="center">

# 🌍🤖 World Labs Robotics Examples: Version 2

**From a text prompt to a world a robot can collide with**  
*Worlds from [World Labs](https://github.com/worldlabsai) [Atlas](https://atlas.worldlabs.ai) · Physics in MuJoCo · GPU simulation on [AMD](https://github.com/AMD) [ROCm](https://rocm.blogs.amd.com/)*

[![Version](https://img.shields.io/badge/version-2.0-success?style=for-the-badge)](#-version-2)
[![World Labs Atlas](https://img.shields.io/badge/World%20Labs-Atlas%20API-black?style=for-the-badge)](https://docs.atlas.worldlabs.ai)
[![AMD ROCm](https://img.shields.io/badge/AMD-ROCm-ED1C24?style=for-the-badge&logo=amd&logoColor=white)](docs/AMD_ROCM.md)
[![License](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-green?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

[**🆕 Version 2**](#-version-2) | [**🚀 Quick Start**](#-quick-start) | [**🎮 Simulation**](docs/SIMULATION_INTEGRATION.md) | [**🔴 AMD GPUs**](docs/AMD_ROCM.md) | [**📦 Marble shutdown**](docs/MARBLE_SHUTDOWN.md)

</div>

---

## 🆕 Version 2

**World Labs is deactivating Marble on January 8, 2027.** Version 1 of this project was built on Marble, so I am updating it to Version 2, which runs on World Labs Atlas (Marble's replacement) and adds simulation on AMD GPUs.

| | Version 1 | Version 2 |
| --- | --- | --- |
| **World generation** | Marble 0.1-mini | [Atlas](https://docs.atlas.worldlabs.ai): images, posed views, Gaussian splats and meshes |
| **Simulation** | Manual import steps | One command builds a MuJoCo scene with working collision |
| **Scale** | One scene at a time | Many copies at once with MuJoCo Warp, with a [guide for AMD Instinct GPUs](docs/AMD_ROCM.md) |
| **Public scenes** | Marble links, which were private | A [3D viewer](docs/PUBLIC_VIEWER.md) hosted from this repository, open to anyone |
| **Your Marble worlds** | Online until January 8, 2027 | [Saved to your computer](docs/MARBLE_SHUTDOWN.md) with one script |

The 15 scenarios and the robot tasks carry over from Version 1, and [six new ones](#-new-in-version-2-made-with-atlas) join them. Ten scenes are ready to explore in 3D so far.

## 📖 About

Hand-built simulation scenes are usually too clean, and real-world data is expensive. This repository has 21 prompts for messy, realistic places where robots struggle, from a cluttered bedroom to a collapsed building, and the scripts to turn them into simulation scenes:

```text
prompt ──► Atlas: image, posed views, splats, mesh ──► MuJoCo scene ──► thousands of copies on an AMD GPU
           generate_with_atlas.py                      build_mujoco_scene.py   run_mjwarp.py
```

The AMD step follows [AMD's own guide](docs/AMD_ROCM.md) and has not been tested on AMD hardware yet.

AMD [completed its acquisition of World Labs](https://newsroom.amd.com/news/amd-completes-acquisition-world-labs/) in November 2026, so both ends of this pipeline now come from the same company. This is an independent project, not affiliated with or endorsed by AMD or World Labs.

## 📸 Visual Catalog & High-Fidelity Prompts
Each blueprint below targets a specific robotics vision or interaction task. The prompts are in [`prompts/scenarios.json`](prompts/scenarios.json).

> [!NOTE]
> Scenes with an **Open in 3D** link were made with Atlas. The other images are from Version 1, made with Marble, and may differ from the prompts, which were rewritten for Atlas. The old Marble links are gone because those worlds were not public ([#1](https://github.com/pgeedh/WorldLab-RoboticsExamples/issues/1)), and no Marble link will open after January 8, 2027. You can generate any of these scenes with Version 2: see [Quick Start](#-quick-start).

### 🤖 New in Version 2: made with Atlas

Six new places for robots to work, generated with [World Labs Atlas](https://atlas.worldlabs.ai) at draft quality and ready to load in MuJoCo from [`worlds/mujoco/`](worlds/mujoco). Each comes with a robot task in [`prompts/core_collection.json`](prompts/core_collection.json).

#### Workshop (Humanoid Tool Use)
> **Task**: Take the hammer from the pegboard and put it in the open drawer of the red tool cabinet.

![Workshop (Humanoid Tool Use)](worlds/api_renders/humanoid_workshop_tool_use_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=humanoid_workshop_tool_use)**

#### Laundromat (Cloth Folding)
> **Task**: Pick one towel from the pile, fold it in quarters and stack it on the folded shirts.

![Laundromat (Cloth Folding)](worlds/api_renders/laundromat_cloth_folding_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=laundromat_cloth_folding)**

#### Greenhouse (Harvesting)
> **Task**: Find the ripe red tomatoes, pick them without bruising and place them in a crate. Leave the green ones.

![Greenhouse (Harvesting)](worlds/api_renders/greenhouse_tomato_harvest_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=greenhouse_tomato_harvest)**

#### Parcel Depot (Bin Picking)
> **Task**: Empty the wire bin: boxes go on the conveyor, soft mailers go in a blue tote.

![Parcel Depot (Bin Picking)](worlds/api_renders/parcel_sorting_bin_picking_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=parcel_sorting_bin_picking)**

#### Laboratory (Bench Automation)
> **Task**: Move one capped tube from the rack on the left bench to the centrifuge and close the lid.

![Laboratory (Bench Automation)](worlds/api_renders/laboratory_bench_automation_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=laboratory_bench_automation)**

#### Restaurant Kitchen (Dishwashing)
> **Task**: Load the stacked plates into the open dishwasher without touching the glasses.

![Restaurant Kitchen (Dishwashing)](worlds/api_renders/commercial_kitchen_dishwashing_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=commercial_kitchen_dishwashing)**

### 🏠 Domestic & Residential

#### Domestic Kitchen (Robotics Training)
> **Prompt**: "A modern domestic kitchen seen from robot eye level, 1.2 metres high. A granite island in the centre holds a white ceramic mug, a clear glass bowl, a stack of plates and a wooden cutting board with a tomato. Oak cabinets and a steel sink line the back wall, a fridge stands on the right. Pale tile floor with a small spill near the island. Soft morning light from a window on the left."

![Domestic Kitchen](worlds/api_renders/domestic_kitchen_robotics_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=domestic_kitchen_robotics)**

#### Cluttered Bedroom (Manipulation)
> **Prompt**: "A small messy bedroom seen from standing eye level. An unmade bed on the left is covered by a tangled pile of laundry with a red t-shirt, blue jeans and white socks. A wooden desk with books and an open drawer stands at the back, and a woven laundry hamper on the right. Magazines and small toy bricks lie on the hardwood floor. Low sunlight through half-open curtains."

![Cluttered Bedroom](worlds/api_renders/cluttered_bedroom_manipulation_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=cluttered_bedroom_manipulation)**

#### Messy Airbnb (Housekeeping)
> **Prompt**: "A lived-in holiday rental living room seen from standing eye level. An open suitcase spills patterned clothes onto a Persian rug. A grey sofa with crumpled blankets stands on the left, and a low coffee table holds a laptop, pizza boxes, drink cans and keys. A television stand and a floor lamp are at the back. Warm lamp light mixed with cool window light, no people."

![Messy Airbnb](worlds/api_renders/messy_airbnb_living_room_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=messy_airbnb_living_room)**

### 🏭 Industrial & Logistics

#### Industrial Warehouse (Navigation)
> **Prompt**: "An industrial warehouse aisle seen from standing eye level. Tall blue and orange pallet racking on both sides holds cardboard boxes, some crushed or torn. Yellow safety lines are painted on a scuffed polished concrete floor with a small puddle. A yellow pallet jack stands on the right and a loaded wooden pallet at the back. Bright high-bay ceiling lights."

![Industrial Warehouse](worlds/api_renders/industrial_warehouse_logistics_thumbnail.jpg)

#### PCB Assembly Line (Fine Motor)
> **Prompt**: "An electronics rework bench seen from a seated worker's eye level. A green circuit board is clamped in a holder in the centre of a blue antistatic mat, beside a soldering station, tweezers, a magnifier lamp and trays of tiny components. Drawers of parts and an oscilloscope stand on a shelf at the back. White wall, bright task lighting."

![PCB Assembly](worlds/api_renders/electronic_assembly_line_pcb_thumbnail.jpg)
👉 **[Open in 3D](https://pgeedh.github.io/WorldLab-RoboticsExamples/viewer/?scene=electronic_assembly_line_pcb)**

#### Data Center (Cable Maintenance)
> **Prompt**: "A data centre aisle seen from standing eye level. Black server racks line both sides. The nearest rack on the left has its door open, showing a dense tangle of blue, red, yellow and black network cables hanging in front of the switches. A small tool cart with a laptop stands in the aisle. Raised white tile floor, green status lights, cool ceiling light."

![Data Center](worlds/api_renders/data_center_wire_maintenance_thumbnail.jpg)

#### Automotive Robotic Cell (Welding)
> **Prompt**: "An automotive welding cell with the power off, seen from standing eye level. Two orange six-axis robot arms stand on either side of a bare steel car body frame on a jig. Yellow safety fencing surrounds the cell, with a control cabinet at the back right. Grey factory floor with weld marks and cable trays, bright white overhead light strips, no people."

![Automotive Cell](worlds/api_renders/automotive_assembly_robotic_cell_thumbnail.jpg)

### 🏥 Service & Commercial

#### Hotel Reception (Concierge)
> **Prompt**: "A grand hotel lobby seen from standing eye level. A long dark wood reception desk with brass lamps stands at the back. A brass luggage cart loaded with suitcases is on the right, and two velvet armchairs around a small table are on the left. Polished marble floor with reflections, tall columns, warm chandelier light, no people."

![Hotel Reception](worlds/api_renders/hotel_reception_concierge_thumbnail.jpg)

#### Restaurant Dining (Crowded Nav)
> **Prompt**: "A crowded restaurant dining room before opening, seen from standing eye level. Round tables with white tablecloths, wine glasses and plates stand close together, with wooden chairs pulled out at odd angles leaving a narrow path through the middle. Brick wall on the left, a bar with bottles at the back. Dim warm light, no people."

![Restaurant Dining](worlds/api_renders/restaurant_dining_service_thumbnail.jpg)

#### Hospital Corridor (Delivery)
> **Prompt**: "A hospital corridor seen from standing eye level. An empty gurney stands diagonally across part of the way, with a red crash cart and an IV pole beside the right wall. White walls with a blue wayfinding stripe and handrails, closed wooden doors on both sides, glossy pale vinyl floor, bright even ceiling light, no people."

![Hospital Corridor](worlds/api_renders/hospital_corridor_medic_thumbnail.jpg)

#### Supermarket Shelves (Inventory)
> **Prompt**: "A supermarket cereal aisle seen from standing eye level. Shelves on both sides are full of colourful boxes, with several clear gaps where products are missing. Price tags run along the shelf edges. A shopping trolley stands on the right, and a few fallen boxes lie on the glossy white floor. Bright even ceiling light, no people."

![Supermarket](worlds/api_renders/retail_supermarket_shelves_thumbnail.jpg)

### 🚧 Outdoor & Unstructured

#### City Sidewalk (Delivery Rover)
> **Prompt**: "A city sidewalk after rain, seen from one metre high. Cracked concrete paving with puddles and wet leaves runs ahead between brick shopfronts on the left and parked cars on the right. A red fire hydrant, a grey parking meter and a parked kick scooter stand along the kerb. Overcast daylight, no people."

![City Sidewalk](worlds/api_renders/city_sidewalk_delivery_thumbnail.jpg)

#### Construction Site (Quadruped Locomotion)
> **Prompt**: "The inside of an unfinished concrete building on a construction site, seen from half a metre high. The ground is mud, gravel and sand. Broken wooden pallets, piles of red bricks and orange-capped rebar lie around, with metal scaffolding on the right and concrete columns at the back. Daylight enters from the open sides, no people."

![Construction Site](worlds/api_renders/construction_site_inspection_thumbnail.jpg)

#### Disaster Zone (Search & Rescue)
> **Prompt**: "The inside of a collapsed concrete building, seen from half a metre high. Broken slabs lean at steep angles over a low passage leading ahead. Twisted rebar, shattered bricks, a crushed metal cabinet and dust cover the ground. A shaft of late daylight enters from an opening at the back, no people."

![Disaster Zone](worlds/api_renders/disaster_rubble_search_thumbnail.jpg)

#### Agricultural Field (Perception)
> **Prompt**: "A path between two rows of green corn plants about 1.5 metres high, seen from one metre high. Some stalks are bent over the path by wind. The path is brown soil with scattered weeds and dry leaves. Dense plants on both sides close off the view, bright midday light."

![Agricultural Field](worlds/api_renders/agricultural_field_crop_thumbnail.jpg)

---

## 📂 Repository Structure

| Path | What it is |
| --- | --- |
| [`prompts/scenarios.json`](prompts/scenarios.json) | The 21 world prompts |
| [`prompts/core_collection.json`](prompts/core_collection.json) | Robot tasks to try in those worlds, such as "plug in the Ethernet cable" |
| [`scripts/generation/generate_with_atlas.py`](scripts/generation/generate_with_atlas.py) | Prompt to splats, mesh and collision boxes |
| [`scripts/sim/build_mujoco_scene.py`](scripts/sim/build_mujoco_scene.py) | World Labs GLB to a MuJoCo scene with working collision |
| [`scripts/sim/run_mjwarp.py`](scripts/sim/run_mjwarp.py) | Many copies of a scene at once with MuJoCo Warp |
| [`worlds/mujoco/`](worlds/mujoco) | Ready-made MuJoCo scenes for the Atlas worlds |
| [`docs/viewer/`](docs/viewer/index.html) | Public 3D viewer for the scenes |
| [`scripts/publish_scenes.py`](scripts/publish_scenes.py) | Adds your worlds to the viewer and the README |
| [`scripts/archive_marble.py`](scripts/archive_marble.py) | Saves Marble worlds before the shutdown |
| [`scripts/check_links.py`](scripts/check_links.py) | Finds world links that are not public |

## ⚡ Quick Start

```bash
python3 -m pip install -r requirements.txt
```

### 1. Try the simulation, no API key needed

This uses an example mesh that World Labs publishes:

```bash
mkdir -p worlds/sim
curl -L --output-dir worlds/sim -O https://wlt-ai-cdn.art/example_exports/rustic_kitchen_with_natural_light/rustic_kitchen_with_natural_light_collider.glb
python3 scripts/sim/build_mujoco_scene.py worlds/sim/rustic_kitchen_with_natural_light_collider.glb \
  --source marble-api --out worlds/sim/kitchen
python3 scripts/sim/run_mjwarp.py worlds/sim/kitchen/scene.xml --worlds 4
```

![The example kitchen in MuJoCo: the World Labs mesh on the left, the collision boxes built from it on the right](docs/mujoco_kitchen.png)

To look around, run `python3 -m mujoco.viewer --mjcf=worlds/sim/kitchen/scene.xml`. Press `3` to show or hide the collision boxes.

### 2. Generate your own world

Create a key on the [Atlas developers page](https://atlas.worldlabs.ai/developers), then:

```bash
export ATLAS_API_KEY=...
python3 scripts/generation/generate_with_atlas.py views domestic_kitchen_robotics   # check the images it saves
python3 scripts/generation/generate_with_atlas.py world domestic_kitchen_robotics   # draft splats and mesh
```

These calls cost credits. The script stops between the two stages so you can check the views before paying for the 3D reconstruction. It prints the command for building the simulation scene when it finishes.

### 3. Scale up on an AMD GPU

[docs/AMD_ROCM.md](docs/AMD_ROCM.md) runs the same scene in AMD's MuJoCo Warp container.

### 4. Share your scenes

Atlas files are private, so this repository includes its own viewer. [docs/PUBLIC_VIEWER.md](docs/PUBLIC_VIEWER.md) shows how to publish your worlds for anyone to walk through.

### Working with a coding agent

World Labs publishes [agent skills for Atlas](https://github.com/worldlabsai/skills) and an [MCP server](https://docs.atlas.worldlabs.ai/mcp).

## 📚 Tutorials

- [Simulation guide: MuJoCo and Isaac Sim](docs/SIMULATION_INTEGRATION.md)
- [Importing World Labs Marble models into NVIDIA Isaac Sim](https://medium.com/@geedhpruthvi/from-imagination-to-simulation-a-complete-guide-to-importing-world-labs-marble-models-into-nvidia-69dde0ed5d6e) (Medium; written for Marble)

## 🤝 Contributing

Have a new robotics use case?

1. Fork the repo.
2. Add your prompt to `prompts/scenarios.json`.
3. Add a matching task to `prompts/core_collection.json`.
4. Run `python3 -m pytest` and `python3 scripts/check_links.py`, then open a pull request.

## 🙏 Built with

[World Labs](https://github.com/worldlabsai) (Atlas) · [AMD](https://github.com/AMD) (ROCm, and the ROCm ports of [MuJoCo Warp](https://github.com/AMD-Ecosystem/mujoco_warp) and [Genesis](https://github.com/AMD-Ecosystem/Genesis)) · [MuJoCo](https://github.com/google-deepmind/mujoco)

## 📜 License
MIT License.

---

<div align="center">
  <b>Made with ❤️ by <a href="https://github.com/pgeedh">Pruthvi Geedh</a></b>
</div>
