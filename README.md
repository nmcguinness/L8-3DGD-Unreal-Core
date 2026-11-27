# Unreal Engine Core Content

A six-block set of notes on **Blueprint fundamentals and design patterns**, and supporting notes and labs on **level design**. 

<!-- Placeholders to resolve: SEMESTER, CLASS_TIMES -->

## 1. Learning Outcomes

On completing these blocks, you will be able to:

### Blueprints

1. Build actors from components, expose the values a designer should tune on each placed instance, and drive motion with events and Timelines instead of Tick.
2. Place each piece of logic in the gameplay framework class whose role and lifetime fit it, and set up Enhanced Input with actions, mapping contexts, modifiers and triggers.
3. Connect Blueprints through interfaces and event dispatchers instead of casts, and show the removed dependency in the Reference Viewer.
4. Compose features from Actor Components and define content as Data Assets, structs and enums, so that adding an item needs no graph edits.
5. Model game state with an enum and a single transition function, and update the HUD from events rather than property bindings.
6. Spawn actors from data, pool actors that are created and destroyed often, and use profiling evidence and team conventions to plan a refactor.
7. Diagnose Blueprint faults with breakpoints, watched values and trace drawing, working from a stated hypothesis.

### Level Design

8. Plan interior spaces greybox-first, with readable zones, sightlines and a lighting hierarchy.
9. Design investigation and puzzles as chains of observation, inference, action and feedback, modelled as state machines.
10. Light interior and exterior scenes with Lumen and post-processing, and keep their lighting cost within a frame budget.

## 2. Repo Structure

| Folder | Purpose |
|:-------|:--------|
| `notes/Blueprints/` | Notes for the six Blueprint sessions |
| `labs/Blueprints/` | Labs for the Blueprint sessions, plus the object inspection lab |
| `notes/LevelDesign/` | Level design, interaction, lighting and puzzle notes |
| `labs/LevelDesign/` | Lighting and playtesting labs |
| `unreal/` | The demo project, `UnrealCore.uproject` |
| `tools/` | Text and Markdown checks used by the repository's commit hooks |

## 3. Contents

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

## 4. Getting Help

1. Re-read the relevant notes and the worked example.
2. Raise it in class or with your group.
3. Post on the module Moodle forum.
4. If still blocked, contact the lecturer, stating what you tried.
