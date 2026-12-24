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

The 15 scenarios and the robot tasks carry over from Version 1, and [six new scenes](#-new-in-version-2-made-with-atlas) are ready to explore in 3D.

## 📖 About

Hand-built simulation scenes are usually too clean, and real-world data is expensive. This repository has 21 prompts for messy, realistic places where robots struggle, from a cluttered bedroom to a collapsed building, and the scripts to turn them into simulation scenes:

```text
prompt ──► Atlas: image, posed views, splats, mesh ──► MuJoCo scene ──► thousands of copies on an AMD GPU
           generate_with_atlas.py                      build_mujoco_scene.py   run_mjwarp.py
```

AMD [completed its acquisition of World Labs](https://newsroom.amd.com/news/amd-completes-acquisition-world-labs/) in November 2026, so both ends of this pipeline now come from the same company. This is an independent project, not affiliated with or endorsed by AMD or World Labs.

## 📸 Visual Catalog & High-Fidelity Prompts
Each blueprint below targets a specific robotics vision or interaction task. The prompts are excerpts; the generation script uses the full versions in [`prompts/scenarios.json`](prompts/scenarios.json).

> [!NOTE]
> The scenes below the first section are from Version 1, made with Marble. Their 3D links are gone because those worlds were not public ([#1](https://github.com/pgeedh/WorldLab-RoboticsExamples/issues/1)), and no Marble link will open after January 8, 2027. You can generate any of these scenes with Version 2: see [Quick Start](#-quick-start).

### 🤖 New in Version 2: made with Atlas

Six new places for robots to work, generated with [World Labs Atlas](https://atlas.worldlabs.ai) at draft quality and ready for [simulation on AMD GPUs](docs/AMD_ROCM.md). Each comes with a robot task in [`prompts/core_collection.json`](prompts/core_collection.json).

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
> **Prompt**: "A hyper-realistic, robot-centric digital twin of a modern domestic kitchen. Captured from a 1.2m height (robot eye level). Key interaction zones include a granite island with specific grasping targets..."

![Domestic Kitchen](worlds/api_renders/domestic_kitchen_robotics_thumbnail.jpg)
👉 **[Explore a similar public kitchen in 3D](https://marble.worldlabs.ai/world/dd1ffaee-f8d5-4632-870e-c37e40d44237)** (by XR_Bootcamp; opens until January 8, 2027)

#### Cluttered Bedroom (Manipulation)
> **Prompt**: "A physically simulated messy bedroom for high-complexity manipulation training... A tangled pile of laundry (red t-shirt, blue jeans, white socks) rests on an unmade bed..."

![Cluttered Bedroom](worlds/api_renders/cluttered_bedroom_manipulation_thumbnail.jpg)

#### Messy Airbnb (Housekeeping)
> **Prompt**: "A 'lived-in' living room state for housekeeping robots. An open suitcase sits on a rug, spilling patterned clothing... The scene tests the robot's ability to distinguish between 'trash' and 'personal items'..."

![Messy Airbnb](worlds/api_renders/messy_airbnb_living_room_thumbnail.jpg)

### 🏭 Industrial & Logistics

#### Industrial Warehouse (Navigation)
> **Prompt**: "A precision-mapped industrial warehouse aisle. High-contrast yellow safety lines painted on polished concrete floors. Metal racking units... Fiducial markers (QR codes) visible on shelf edges..."

![Industrial Warehouse](worlds/api_renders/industrial_warehouse_logistics_thumbnail.jpg)

#### PCB Assembly Line (Fine Motor)
> **Prompt**: "Macro-photography view of an electronics assembly workbench. A green PCB (Printed Circuit Board) is clamped in a holder... Nearby components: a tray of tiny 0402 resistors..."

![PCB Assembly](worlds/api_renders/electronic_assembly_line_pcb_thumbnail.jpg)

#### Data Center (Cable Maintenance)
> **Prompt**: "**System Role:** Senior Simulation Engineer specializing in Deformable Linear Objects (DLOs)... **Objective:** Generate a high-fidelity 3D simulation environment for 'Data Center Cable Remediation'..."

![Data Center](worlds/api_renders/data_center_wire_maintenance_thumbnail.jpg)

#### Automotive Robotic Cell (Welding)
> **Prompt**: "A Next-Gen Automotive Welding Station. Two high-fidelity 6-DOF orange robotic arms (Glossy industrial paint) positioned for spot welding... Bright, clinical overhead LED strips (6500K) combined with intense localized blue-white welding arc light..."

![Automotive Cell](worlds/api_renders/automotive_assembly_robotic_cell_thumbnail.jpg)

### 🏥 Service & Commercial

#### Hotel Reception (Concierge)
> **Prompt**: "A 5-star hotel lobby designed for social navigation. Polished marble floors reflecting the environment... The space is populated with 'ghost' proxies of people... Luggage carts with brass railings..."

![Hotel Reception](worlds/api_renders/hotel_reception_concierge_thumbnail.jpg)

#### Restaurant Dining (Crowded Nav)
> **Prompt**: "A dense restaurant dining floor layout. Round tables covered in white cloth... Chairs are pulled out at irregular angles, narrowing the navigation path to <60cm. Ambient lighting is dim/moody..."

![Restaurant Dining](worlds/api_renders/restaurant_dining_service_thumbnail.jpg)

#### Hospital Corridor (Delivery)
> **Prompt**: "A sterile, bright hospital corridor. High-gloss vinyl flooring. Walls are white with color-coded wayfinding strips. Obstacles include a crash cart... Lighting is clinical fluorescent..."

![Hospital Corridor](worlds/api_renders/hospital_corridor_medic_thumbnail.jpg)

#### Supermarket Shelves (Inventory)
> **Prompt**: "A planogram-compliant supermarket aisle. Shelves are fully stocked with colorful cereal boxes... Several items are intentionally missing (out-of-stock) to test gap detection. Price tags on the shelf edge are legible..."

![Supermarket](worlds/api_renders/retail_supermarket_shelves_thumbnail.jpg)

### 🚧 Outdoor & Unstructured

#### City Sidewalk (Delivery Rover)
> **Prompt**: "First-person view from a delivery rover on a city sidewalk. Paved concrete slabs with cracks and chewing gum stains. A fire hydrant (red) and a parking meter (gray) act as static obstacles..."

![City Sidewalk](worlds/api_renders/city_sidewalk_delivery_thumbnail.jpg)

#### Construction Site (Quadruped Locomotion)
> **Prompt**: "An active, high-density construction zone... Chaotic mix of deep mud, loose gravel (grain size 2-5cm), and compacted sand. Obstacles: Scattered wooden pallets (broken), irregular piles of red bricks, and protruding bright orange safety rebar..."

![Construction Site](worlds/api_renders/construction_site_inspection_thumbnail.jpg)

#### Disaster Zone (Search & Rescue)
> **Prompt**: "A simulated post-earthquake rubble pile. Broken slabs of concrete, twisted rebar, and shattered glass... Atmospheric dust/haze reduces visibility to 80%. Lighting is low-angle, simulating dusk..."

![Disaster Zone](worlds/api_renders/disaster_rubble_search_thumbnail.jpg)

#### Agricultural Field (Perception)
> **Prompt**: "A robotic agriculture perception dataset. Parallel rows of green corn crops, approximately 1.5m high. The inter-row path is dirt with random weeds. Sunlight is directly overhead (noon)..."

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
curl -LO https://wlt-ai-cdn.art/example_exports/rustic_kitchen_with_natural_light/rustic_kitchen_with_natural_light_collider.glb
python3 scripts/sim/build_mujoco_scene.py rustic_kitchen_with_natural_light_collider.glb \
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
