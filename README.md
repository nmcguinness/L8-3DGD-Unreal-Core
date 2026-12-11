---
title: "Unreal Engine Core Content"
module-code: "COMP I8015"
module-title: "3D Game Development"
programme: "BSc (Hons) in Computing in Games Development"
stage: 4
institution: "DkIT"
author: "Niall McGuinness"
academic-year: "2026-27"
last-updated: "2026-12-04"
engine_version: "UE 5.9"
---

# Unreal Engine Core Content

A six-week block on Blueprint fundamentals and design patterns, built in one shared demo project, with supporting notes and labs on level design.

---

## 1. Learning Outcomes

On completing the block, you will be able to:

### 1.1 Blueprints

1. Build **actors** from **components**, expose the values a designer should tune on each placed instance, and drive motion with **events** and **Timelines** instead of **Tick**.
2. Place each piece of logic in the **gameplay framework** class whose role and lifetime fit it, and set up **Enhanced Input** with actions, mapping contexts, modifiers and triggers.
3. Connect Blueprints through **interfaces** and **event dispatchers** instead of **casts**, and show the removed dependency in the **Reference Viewer**.
4. Compose features from **Actor Components** and define content as **Data Assets**, **structs** and **enums**, so that adding an item needs no graph edits.
5. Model **game state** with an enum and a single **transition function**, and update the **HUD** from events rather than property bindings.
6. **Spawn** actors from data, **pool** actors that are created and destroyed often, and use **profiling** evidence and **team conventions** to plan a **refactor**.
7. Diagnose Blueprint faults with **breakpoints**, **watched values** and **trace drawing**, working from a stated **hypothesis**.

### 1.2 Level Design

8. Plan **interior spaces** **greybox-first**, with readable **zones**, **sightlines** and a **lighting hierarchy**.
9. Design **investigation** and **puzzles** as chains of observation, inference, action and feedback, modelled as **state machines**.
10. Light interior and exterior scenes with **Lumen** and **post-processing**, and keep their lighting cost within a **frame budget**.

---

## 2. Repo Structure

| Path | Contents |
|:---|:---|
| `notes/` | Notes, in `Blueprints/` (`nn_`) and `LevelDesign/` |
| `labs/` | Labs, in `Blueprints/` (`lab_n_`) and `LevelDesign/` |
| `unreal/` | The UE demo project, `UnrealCore.uproject`, used by every demo and lab. Finished versions are in `Content/GD/NotesNN/`; your work goes in `Content/Student/LabNN/` |

---

## 3. Contents

Documents are published week by week, so links to later weeks resolve once each week is released.

| Nr | Topic | Notes | Lab / Exercises |
|:---|:---|:---|:---|
| 1 | Blueprint Fundamentals | [01_blueprint_fundamentals](notes/Blueprints/01_blueprint_fundamentals.md) | [lab_1_interactive_door](labs/Blueprints/lab_1_interactive_door.md) |
| 2 | Gameplay Framework and Input | [02_gameplay_framework_and_input](notes/Blueprints/02_gameplay_framework_and_input.md) | [lab_2_player_and_interaction_trace](labs/Blueprints/lab_2_player_and_interaction_trace.md) |
| 3 | Communication and Decoupling | [03_communication_and_decoupling](notes/Blueprints/03_communication_and_decoupling.md) | [lab_3_interface_and_dispatcher_puzzle](labs/Blueprints/lab_3_interface_and_dispatcher_puzzle.md) |
| 4 | Composition and Data | [04_composition_and_data](notes/Blueprints/04_composition_and_data.md) | [lab_4_inventory_component_and_items](labs/Blueprints/lab_4_inventory_component_and_items.md) |
| 5 | State and UI (WIP - Adding 14/12/26) | [05_state_and_ui](notes/Blueprints/05_state_and_ui.md) | [lab_5_game_loop_and_hud](labs/Blueprints/lab_5_game_loop_and_hud.md) |
| 6 | Production Architecture (WIP - Adding 14/12/26) | [06_production_architecture](notes/Blueprints/06_production_architecture.md) | [lab_6_pooling_and_refactor_clinic](labs/Blueprints/lab_6_pooling_and_refactor_clinic.md) |

---

## 4. Supplementary Material

These resources sit outside the weekly sequence. Use them alongside the notes when you design and greybox your group game's levels.

| Resource | Type | Use it for |
|:---|:---|:---|
| [Game design](notes/LevelDesign/game_design.md) | Reading | Generating and assessing game ideas, and applying level design heuristics for spatial readability |
| [Interior level design](notes/LevelDesign/interior_level_design.md) | Reading | Laying out interior spaces greybox-first, with zones, sightlines and a lighting hierarchy |
| [Interaction design](notes/LevelDesign/interaction_design.md) | Reading | Designing clues that reward observation and inference, so investigation feels satisfying |
| [Puzzle architecture](notes/LevelDesign/puzzle_architecture.md) | Reading | Modelling puzzles as state machines and causal chains before you build them |
| [Interior environment optimisation](notes/LevelDesign/interior_lighting_design.md) | Reading | Keeping interior lighting, geometry and streaming within budget, and profiling from greybox onwards |

### 4.1 Extra Labs

Three labs sit outside the weekly sequence. Use them when your group game needs the feature they build.

| Lab | Effect | New skill | Use after |
|:---|:---|:---|:---|
| [Object inspection system](labs/Blueprints/lab_2_inspection_system_part_a.md) | An inspect view for the Examine verb | Interfaces, scene capture and widgets working together | Notes 03 |
| [Realistic interior and exterior lighting](labs/LevelDesign/lab_1_realistic_interior_lighting.md) | Lit interior and exterior scenes | Lumen, sky lighting, locked exposure and post-processing | Interior environment optimisation |
| [Playtesting: Stage 3 audit and Stage 4 testing](labs/LevelDesign/lab_3_playtesting_stages_3_to_4.md) | A validation session and an A/B comparison | Testing one controlled variable and auditing the data you hold | Your Stage 3 playtest |

---

## 5. Getting Help

1. Ask during the lab, because most Blueprint problems are faster to diagnose with the graph on screen.
2. Check the lab's Debugging and Pitfalls table and the notes' Common Pitfalls table. They cover the failures seen most often.
3. Compare your Blueprint with the finished version in `Content/GD/NotesNN/LabNN/`, because a difference between the two usually points at the fault.
4. Post on the Moodle forum. Include a screenshot of the graph and of the `Output Log`, so others can reproduce the problem.
5. Report errors in the notes or labs on the Moodle forum, naming the file and section.
