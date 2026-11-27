# COMP I8015 - 3D Game Development

This repository holds the Unreal Engine 5 core material for 3D Game Development: six weekly sessions on **Blueprint fundamentals and design patterns**, and supporting notes and labs on **level design**. It is for Stage 4 students who build their group games in Blueprints and have had no formal Unreal training. Read the notes for a session first, then work through its lab in the demo project, comparing your result with the finished version.

<!-- Placeholders to resolve: SEMESTER, CLASS_TIMES -->

## 1. Module at a Glance

| Item | Detail |
|:-----|:-------|
| Module code | COMP I8015 |
| Programme | BSc (Hons) in Computing in Games Development |
| Stage | 4 |
| Semester | SEMESTER |
| Class | CLASS_TIMES |
| Lecturer | Niall McGuinness |

## 2. Assessment

This material has no assessment of its own. It supports the group games built in PROJ I8006 - Collaborative Project; assessment briefs and weights are on Moodle for each module.

## 3. How to Use This Repository

1. Read the week's notes in `notes/Blueprints/` before class, because each session starts from the notes' framing question.
2. In class, each two-hour session follows the same cycle: framing question (5 minutes), theory (30), demo (20), lab (55), wrap-up (10).
3. Do the lab in the demo project, in your own folder `Content/Student/LabNN/` (for example `Content/Student/Lab01/`). Every lab starts from the shared level `Content/GD/Shared/Levels/Lvl_Lab`, which you save as `Content/Student/LabNN/Maps/Lvl_LabNN`. The finished version of each lab is in `Content/GD/NotesNN/LabNN/` for comparison; do not edit it, because the next lab starts from it.
4. Each lab's Checkpoint lines tell you what you should see before moving on. Extension tasks are optional.
5. Read the level design notes alongside your group game's design and greybox work; they are not tied to a Blueprint week.

| Folder | Purpose |
|:-------|:--------|
| `notes/Blueprints/` | Notes for the six Blueprint sessions |
| `labs/Blueprints/` | Labs for the Blueprint sessions, plus the object inspection lab |
| `notes/LevelDesign/` | Level design, interaction, lighting and puzzle notes |
| `labs/LevelDesign/` | Lighting and playtesting labs |
| `unreal/` | The demo project, `UnrealCore.uproject` |
| `tools/` | Text and Markdown checks used by the repository's commit hooks |

Inside the demo project, `Content/GD/NotesNN/` holds each notes document's in-class demo in `Demo/` and the finished lab in `LabNN/`. Assets used by more than one lab are in `Content/GD/Shared/`. Inside each folder, assets are sorted into `Blueprints/`, `Components/`, `Interfaces/`, `Data/`, `Input/`, `Levels/` and `Extension/`, each created only when needed. Use the same subfolders in your own `Content/Student/LabNN/` folder, with your levels in `Maps/`.

## 4. Contents

### Blueprints

| Week | Topic | Notes | Lab / Exercises |
|:-----|:------|:------|:----------------|
| 1 | **Blueprint fundamentals** - actors, components, variables, events, Timelines and the debugger | [Notes](notes/Blueprints/01_blueprint_fundamentals.md) | [Lab 1 - Interactive Door](labs/Blueprints/lab_1_interactive_door.md) |
| 2 | **Gameplay framework and input** - framework roles, possession, Enhanced Input and line traces | [Notes](notes/Blueprints/02_gameplay_framework_and_input.md) | [Lab 2 - Player and Interaction Trace](labs/Blueprints/lab_2_player_and_interaction_trace.md) |
| 3 | **Communication and decoupling** - casts, Blueprint Interfaces and Event Dispatchers | [Notes](notes/Blueprints/03_communication_and_decoupling.md) | [Lab 3 - Interface and Dispatcher Puzzle](labs/Blueprints/lab_3_interface_and_dispatcher_puzzle.md) |
| 4 | **Composition and data** - Actor Components, structs, enums, Data Assets and Type Object | [Notes](notes/Blueprints/04_composition_and_data.md) | [Lab 4 - Inventory Component and Items](labs/Blueprints/lab_4_inventory_component_and_items.md) |
| 5 | **State and UI** - game phase as state, service access, event-driven HUD | Not yet published | Not yet published |
| 6 | **Production architecture** - spawning, object pooling, profiling and team conventions | Not yet published | Not yet published |
| - | **Object inspection** - an inspect view for the Examine verb using interfaces, scene capture and widgets | - | [Lab 2 - Building an Object Inspection System](labs/Blueprints/lab_2_inspection_system_part_a.md) |

### Level Design

| Topic | Notes | Lab / Exercises |
|:------|:------|:----------------|
| **Game design** - ideation, level design heuristics, systems thinking and spatial readability | [Notes](notes/LevelDesign/game_design.md) | - |
| **Interior level design** - spatial grammar, lighting hierarchy and production-ready layout | [Notes](notes/LevelDesign/interior_level_design.md) | - |
| **Interaction design** - investigation satisfaction through observation, inference and feedback | [Notes](notes/LevelDesign/interaction_design.md) | - |
| **Puzzle architecture** - puzzles as state machines, causal chains and gating patterns | [Notes](notes/LevelDesign/puzzle_architecture.md) | - |
| **Interior environment optimisation** - lighting cost, geometry, profiling and level streaming | [Notes](notes/LevelDesign/interior_lighting_design.md) | - |
| **Realistic lighting** - interior and exterior lighting with Lumen and post-processing | - | [Lab 1 - Realistic Interior and Exterior Lighting](labs/LevelDesign/lab_1_realistic_interior_lighting.md) |
| **Playtesting** - Stage 3 data audit and Stage 4 validation and comparative testing | - | [Playtesting Lab - Stage 3 Audit and Stage 4 Testing](labs/LevelDesign/lab_3_playtesting_stages_3_to_4.md) |

## 5. Tools and Setup

| Tool | Version | Notes |
|:-----|:--------|:------|
| Unreal Engine | 5.9 | Open `unreal/UnrealCore.uproject`. Assets saved in 5.9 do not open in older engines. No extra plugins are needed |
| Enhanced Input | Built in | The default input system from Week 2. Legacy Input is described as a fallback in [Week 2 notes, Section 4.6](notes/Blueprints/02_gameplay_framework_and_input.md) |
| Git | Any current version | Clone with plain Git; the repository does not use Git LFS |

## 6. Conventions Used in the Notes

- **Bold** marks a term defined in the note's glossary.
- `Code` marks an asset, node, panel, property, file or folder name.
- Lab steps end with a **Checkpoint** line stating what you should see.
- Debugging and Pitfalls tables give a symptom, its likely cause, how to confirm it and the fix.
- Diagrams are Mermaid with a text description; `IMAGE` comments mark screenshots still to be added.

## 7. Getting Help

1. Re-read the relevant notes and the worked example.
2. Raise it in class or with your group.
3. Post on the module Moodle forum.
4. If still blocked, contact the lecturer, stating what you tried.
