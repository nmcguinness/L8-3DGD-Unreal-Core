---
title: "Lab 2 - Player and Interaction Trace"
doc-type: "lab"
module-code: "COMP I8015"
module-title: "3D Game Development"
programme: "BSc (Hons) in Computing in Games Development"
stage: 4
institution: "Dundalk Institute of Technology (DkIT)"
author: "Niall McGuinness"
prerequisites: ["02_gameplay_framework_and_input.md", "lab_1_interactive_door.md"]
feeds_into: []
last-updated: "2026-11-26"
---

# Lab 2 - Player and Interaction Trace

## 1. Overview

You will replace the template character with your own `BP_PlayerCharacter`, driven by Enhanced Input, and a `BP_CourseGameMode` that spawns it. Instead of walking into a trigger, the player looks at the door and presses Interact: a line trace from the camera finds the door and tells it to toggle. The trace reaches the door by casting to `BP_Door`, which works but ties the player to one door class; Lab 3 removes that cast.

---

## 2. What You Will Learn

| Skill | You can... |
|:------|:-----------|
| Assign framework roles | Say which class spawns the pawn, which possesses it, and which owns the input mappings |
| Set up Enhanced Input | Create Input Actions and a Mapping Context, and explain what each modifier on `W` and the mouse does |
| Possess a custom pawn | Make a level spawn `BP_PlayerCharacter` through a game mode override, without changing project settings |
| Trace from the camera | Build a line trace from the camera's position and facing, and read `Hit Actor` from the result |
| Move behaviour behind an event | Give the door a `ToggleDoor` event that any caller can use |
| Diagnose a trace | Use debug drawing and a breakpoint to see what a trace hit |

---

## 3. Before You Start

| Item | Check |
|:-----|:------|
| Engine version | Unreal Engine 5.9 |
| Lab 1 | Your `BP_Door` is in `Content/Student/Lab01/Blueprints` and `Lvl_Lab01` in `Content/Student/Lab01/Maps`. If they are not finished, copy `Content/GD/Notes01/Lab01/Blueprints/BP_Door` and `Content/GD/Notes01/Lab01/Levels/Lvl_Lab01` into those folders instead |
| Notes | You have read `02_gameplay_framework_and_input.md`, Section 4 |
| Your folder | You work in `Content/Student/Lab02`, with Blueprints in `Blueprints/`, Input Actions and the Mapping Context in `Input/`, and levels in `Maps/`. The finished version in `Content/GD/Notes02/Lab02` uses the same subfolders, with its level in `Levels/`, and is for comparison only. Its input assets are in `Content/GD/Shared/Input`, because Labs 2 to 4 all use them |
| Same-named assets | The project already contains `IA_Move` and `IA_Look` from the template (`Content/Input`) and finished copies in `Content/GD`. When a list offers several assets with one name, hover each entry and pick the one whose path is in `Content/Student/Lab02` (for example `Content/Student/Lab02/Input`) |

---

## 4. Plan

Before you open the editor, draw a sequence diagram on paper for one press of `E` while the player looks at the closed door. Start from the key press and end with the door's Timeline playing. The outline below shows the participants; you add the messages between them.

```mermaid
sequenceDiagram
    accTitle: Lab 2 plan outline with the messages left for you to complete
    accDescr: Four participants from left to right are the keyboard, the Enhanced Input subsystem, BP_PlayerCharacter and BP_Door. The messages between them are left for you to draw.
    participant K as Keyboard
    participant S as Enhanced Input subsystem
    participant P as BP_PlayerCharacter
    participant D as BP_Door
    Note over K,D: Your messages from the E press to the Timeline playing
```

Your plan is complete when it answers three questions:

1. Which asset turns the `E` key into the `IA_Interact` action, and when is it registered?
2. What two values define the trace, and where does each come from?
3. What does the player know about the door, and what does the door know about the player?

---

## 5. Steps

### Step 1 - Copy Last Week's Door and Level

Copying keeps your Lab 1 result working while you change the door for Lab 2.

1. In the `Content Browser`, create the folder `Content/Student/Lab02` with subfolders `Blueprints` and `Maps`.
2. Right-click `Content/Student/Lab01/Blueprints/BP_Door`, choose `Duplicate`, and name the copy `BP_Door`. Drag it into `Content/Student/Lab02/Blueprints` and choose `Move Here`.
3. Do the same with `Content/Student/Lab01/Maps/Lvl_Lab01`, naming the copy `Lvl_Lab02` and moving it into `Content/Student/Lab02/Maps`.
4. Open `Lvl_Lab02`. Select the door, press `Delete`, and drag `Content/Student/Lab02/Blueprints/BP_Door` into the level in its place.
5. Save the level.

**Checkpoint:** `Content/Student/Lab02/Blueprints` holds `BP_Door` and `Content/Student/Lab02/Maps` holds `Lvl_Lab02`. Selecting the door in the level and hovering its name in `Details` shows the path `/Game/Student/Lab02/Blueprints/BP_Door`.

### Step 2 - Give the Door a Toggle Event

The door should not decide who opens it; it should offer one action that anyone can call. A custom event is the right tool because the work it starts takes time (the Timeline).

1. Open `Content/Student/Lab02/Blueprints/BP_Door`.
2. In the `Event Graph`, delete `On Component Begin Overlap (Trigger)`, `On Component End Overlap (Trigger)`, both `Get Player Pawn`, both `Equal (Object)` and both `Branch` nodes.
3. In `Components`, select `Trigger` and press `Delete`.
4. Add a `Boolean` variable `bIsOpen`. Set `Category` to `Door` and `Tooltip` to `True while the door is open or opening.` Leave `Instance Editable` off: the door's state is not a designer setting.
5. Right-click the graph and choose `Add Custom Event`. Name it `ToggleDoor`.
6. From `ToggleDoor`, add `Set bIsOpen`. Feed it `NOT` of `Get bIsOpen` (search `NOT Boolean`).
7. From `Set bIsOpen`, add a `Branch`. Connect `Get bIsOpen` to `Condition`. Connect `True` to `DoorTimeline` `Play` and `False` to `DoorTimeline` `Reverse`.
8. Compile and save.

**Checkpoint:** the graph has three chains: `Event BeginPlay` to `Set Play Rate`; `ToggleDoor` to `Set bIsOpen` to `Branch` to `Play` or `Reverse`; and `DoorTimeline` `Update` to `Set Relative Rotation`. Compiling shows no errors and no warnings.

### Step 3 - Create the Input Actions

An Input Action describes what the player wants to do, independent of which key does it.

1. In `Content/Student/Lab02`, create a folder `Input`.
2. Right-click inside it, choose `Input > Input Action`, and name it `IA_Move`. Open it and set `Value Type` to `Axis2D (Vector2D)`. Save.
3. Repeat for `IA_Look` (`Axis2D (Vector2D)`).
4. Repeat for `IA_Interact` (`Digital (bool)`).

**Checkpoint:** `Content/Student/Lab02/Input` holds three Input Actions, and hovering each shows the `Value Type` you set.

### Step 4 - Map the Keys

The Mapping Context binds keys to actions. Modifiers reshape the raw key value into the value the action expects.

1. In `Content/Student/Lab02/Input`, right-click and choose `Input > Input Mapping Context`. Name it `IMC_Default` and open it.
2. Click `+` beside `Mappings` and pick `IA_Move` from your folder. Add four keys under it and set their modifiers:

| Key | Modifiers | Why |
|:----|:----------|:----|
| `W` | `Swizzle Input Axis Values` (order `YXZ`) | A key gives a value on X; swizzling moves it to Y, which the graph treats as forward |
| `S` | `Swizzle Input Axis Values` (`YXZ`), then `Negate` | Backward is forward made negative |
| `A` | `Negate` | Left is right made negative |
| `D` | none | Right is positive X already |

3. Add a mapping for `IA_Look` with key `Mouse XY 2D-Axis` and modifier `Negate` with only `Y` ticked. Without it, moving the mouse up looks down.
4. Add a mapping for `IA_Interact` with key `E`.
5. Save.

<!-- IMAGE: search "UE5 Input Mapping Context editor Swizzle Input Axis Values Negate modifier" -->

**Checkpoint:** `IMC_Default` lists six mappings: four under `IA_Move`, one under `IA_Look`, one under `IA_Interact`, each with the modifiers in the table.

### Step 5 - Create the Player Character

`Character` gives you a capsule, a skeletal mesh slot and `Character Movement` (walking, falling, collision) for free; you add only the camera.

1. In `Content/Student/Lab02/Blueprints`, create a `Blueprint Class` with parent `Character`. Name it `BP_PlayerCharacter` and open it.
2. In `Components`, select `CapsuleComponent`, click `Add`, choose `Camera`, and name it `FirstPersonCamera`.
3. With `FirstPersonCamera` selected, set `Location` Z to `64` and tick `Use Pawn Control Rotation`. The camera then follows the controller's look direction.
4. Add a `Float` variable `InteractRange` (`Category` `Interaction`, `Tooltip` `How far ahead of the camera the Interact trace reaches, in centimetres.`). Compile, then set its default to `300`.

**Checkpoint:** the `Viewport` shows a capsule with a camera icon near its top. `Components` lists `FirstPersonCamera` under `CapsuleComponent`.

### Step 6 - Register the Mapping Context

Input mappings belong to a local player, which the pawn reaches through its controller. Until the context is added, no key reaches your actions.

1. From `Event BeginPlay`, add `Get Controller` and `Cast To PlayerController`.
2. Drag from `As Player Controller`, search `Enhanced Input Local Player Subsystem`, and add the getter.
3. Drag from the subsystem and add `Add Mapping Context`. Set `Mapping Context` to `IMC_Default` from `Content/Student/Lab02/Input`. Leave `Priority` at `0`.
4. Connect the cast's `then` to `Add Mapping Context`.

**Checkpoint:** `Event BeginPlay` runs `Cast To PlayerController`, then `Add Mapping Context` with your `IMC_Default` selected.

### Step 7 - Move

`IA_Move` reports a 2D value: Y is forward and back, X is right and left, after the modifiers in Step 4.

1. Right-click the graph and search `IA_Move`. Under `Enhanced Action Events`, several entries appear. Add one, select the node, and in `Details` check that `Input Action` is the one in `Content/Student/Lab02/Input`; change it if not.
2. Drag from `Action Value` and add `Break Vector2D`.
3. From `Triggered`, add `Add Movement Input` with `World Direction` from `Get Actor Forward Vector` and `Scale Value` from `Y`.
4. Chain a second `Add Movement Input` with `World Direction` from `Get Actor Right Vector` and `Scale Value` from `X`.

**Checkpoint:** compile with no errors. The `IA_Move` node's `Details` show your own `IA_Move`.

### Step 8 - Look

1. Add the `IA_Look` event the same way, checking `Input Action` in `Details`.
2. `Break Vector2D` on `Action Value`. From `Triggered`, add `Add Controller Yaw Input` with `Val` from `X`, then `Add Controller Pitch Input` with `Val` from `Y`.
3. Compile and save.

**Checkpoint:** the graph has `Event BeginPlay`, `IA_Move` and `IA_Look` chains, and compiles with no errors and no warnings.

### Step 9 - Spawn Your Character with a Game Mode

The game mode decides which pawn class is spawned for the player. Overriding it in one level leaves every other level, and the project default, unchanged.

1. In `Content/Student/Lab02/Blueprints`, create a `Blueprint Class` with parent `Game Mode Base`. Name it `BP_CourseGameMode` and open it.
2. In `Class Defaults`, set `Default Pawn Class` to your `BP_PlayerCharacter`. Compile and save.
3. In `Lvl_Lab02`, open `Window > World Settings`. Under `Game Mode`, set `GameMode Override` to `BP_CourseGameMode`. Save the level.

**Checkpoint:** press `Play`. There are no template arms on screen. `W`, `A`, `S` and `D` move you, and the mouse turns and tilts the view in the expected directions.

### Step 10 - Trace from the Camera

A line trace asks the physics scene what lies along a line. Starting at the camera and following its forward vector means the line goes where the player is looking.

1. Add the `IA_Interact` event, checking `Input Action` in `Details`.
2. Drag `FirstPersonCamera` into the graph. From it, add `Get World Location` and `Get Forward Vector`.
3. Multiply the forward vector by `Get InteractRange` (search `*` from the vector pin), then add the result to the world location (search `+`). This is the trace end.
4. From `Started`, add `Line Trace By Channel`. Connect `Start` to the world location and `End` to the sum. Leave `Trace Channel` at `Visibility` and `Draw Debug Type` at `None`.
5. From the trace, add a `Branch` with `Condition` from the trace's `Return Value`.

**Checkpoint:** compile with no errors. `Line Trace By Channel` has `Start` and `End` connected and is followed by a `Branch` on `Return Value`.

### Step 11 - Cast and Toggle the Door

The trace reports any actor it hits. Casting checks that it is a door and gives you access to the door's events.

1. Drag from the trace's `Out Hit` and add `Break Hit Result`.
2. Drag from `Hit Actor` and search `Cast To BP_Door`. Several entries appear, one for each `BP_Door` in the project. Hover each and pick the one for `/Game/Student/Lab02/Blueprints/BP_Door`.
3. Connect `Branch` `True` to the cast.
4. From `As BP Door`, add `Toggle Door`, and connect the cast's `then` to it.
5. Compile and save.

**Checkpoint:** press `Play`, walk up to the door and look at it from within three metres. Press `E`: the door swings open. Look at the open door itself and press `E` again: it closes.

### Step 12 - Diagnose a Door That Will Not Close

This step reproduces a fault found while building this lab, so you can practise reading a trace rather than guessing.

1. Press `Play`, open the door with `E`, then look straight through the open doorway at the far wall or sky and press `E` again.

Symptom: the door stays open, and nothing appears in the `Output Log`.

Diagnose it. These tools are available; you choose where to use them:

- On `Line Trace By Channel`, set `Draw Debug Type` to `For Duration` to see each trace as a line in the level for a few seconds: red until it hits, green after.
- Set a breakpoint (`F9`) on the `Branch` after the trace or on the cast, and hover `Return Value`, `Hit Actor` or the cast's result while paused.

Write down your hypothesis before you press `Play` again, then confirm or reject it. When you have the cause, set `Draw Debug Type` back to `None`, remove your breakpoints, compile and save.

**Checkpoint:** you can state what the trace hit, or why it hit nothing, when the door did not close, and how the player has to aim to close it.

### Fallback: Legacy Input

Enhanced Input is the default in Unreal Engine 5 and is what this course uses. Older projects and tutorials use the Legacy Input system (Action and Axis Mappings in `Project Settings > Input`, with `InputAction` and `InputAxis` events). If you meet it in a group project, read `02_gameplay_framework_and_input.md` Section 4.6 before converting it. Do not mix the two systems for the same action.

---

## 6. Debugging and Pitfalls

| Symptom | Likely cause | How to confirm | Fix |
|:--------|:-------------|:---------------|:----|
| Keys do nothing at all | `IMC_Default` is never added, or a different `IMC_Default` was selected | Breakpoint on `Add Mapping Context`; check it is reached and which asset is set | Connect the cast's `then`; select the context in `Content/Student/Lab02/Input` |
| Keys do nothing, but `Add Mapping Context` runs | An event node uses the template's or the course's `IA_Move` instead of yours | Select the event node and read `Input Action` in `Details` | Set `Input Action` to your asset |
| The template arms appear, not your character | The level has no `GameMode Override`, or it points to another game mode | `Window > World Settings`, `GameMode Override` | Set it to your `BP_CourseGameMode` |
| `W` strafes instead of moving forward | `W` is missing the swizzle modifier | Open `IMC_Default` and check `W` | Add `Swizzle Input Axis Values` (`YXZ`) |
| Moving the mouse up looks down | The mouse mapping has no `Negate` on Y | Open `IMC_Default` and check `Mouse XY 2D-Axis` | Add `Negate` with only `Y` ticked |
| `E` does nothing when looking at the door | The trace starts at the actor, not the camera, or `InteractRange` is 0 | `Draw Debug Type` `For Duration`; watch where the line starts and how long it is | Use `FirstPersonCamera` for both start and direction; set `InteractRange` to 300 after compiling |
| The trace hits the door but nothing happens | The cast targets a different `BP_Door` class | Breakpoint on the cast; execution leaves through `Cast Failed` | Recreate the cast and pick `/Game/Student/Lab02/Blueprints/BP_Door` |
| The door will not close | The open door has swung out of the trace line | `Draw Debug Type` `For Duration`; the line passes through the doorway | Aim at the door itself; see Reflective Question 3 |

---

## 7. Production Checklist

| Requirement | Done |
|:------------|:-----|
| `BP_Door`, `BP_PlayerCharacter` and `BP_CourseGameMode` compile with no errors and no warnings | |
| `BP_Door` has no trigger and opens and closes only through `ToggleDoor` | |
| Every Enhanced Input event uses an action from `Content/Student/Lab02/Input` | |
| `IMC_Default` is added once, at `Event BeginPlay` | |
| The level's `GameMode Override` is `BP_CourseGameMode`; project settings are unchanged | |
| `Draw Debug Type` is back to `None` and no breakpoints remain | |
| The cast to `BP_Door` is still in place: Lab 3 removes it | |

---

## 8. Extension

1. **Gamepad.** Add `Gamepad Left Thumbstick 2D-Axis` (modifier `Dead Zone`) to `IA_Move`, `Gamepad Right Thumbstick 2D-Axis` (`Dead Zone`) to `IA_Look`, and `Gamepad Face Button Left` to `IA_Interact`. Acceptance: with a controller, you can complete the Step 11 checkpoint, and pushing the right stick up looks up. If it looks down, decide which modifier fixes it and add it.
2. **Research: a dedicated interaction channel.** The trace uses `Visibility`, so anything visible blocks it, including glass and decals with collision. Research custom trace channels in `Project Settings > Collision`, then design how your group game would use one for interactables. Acceptance: a short note stating the channel's default response, which object types block it, and one bug from your own game that it would prevent. Do not change this project's settings; the note is the deliverable.

---

## 9. Reflective Questions

1. The mapping context is added in `BP_PlayerCharacter`. Argue for or against moving it to a `PlayerController` Blueprint, considering what happens when the player's pawn dies and respawns, or when they possess a vehicle.
2. `bIsOpen` is not Instance Editable but `OpenAngle` is. State the rule you are applying, and name one variable in your group game that is on the wrong side of it.
3. Closing the door requires aiming at the swung-open slab. Is that a bug or a design choice? Propose a change to `BP_Door` that makes closing easier, and say what it would cost.
4. The player now casts to `BP_Door`. List what would have to change in `BP_PlayerCharacter` to also open a chest, a lever and a lift with the same key.

---

## 10. How This Builds

Lab 3 deletes the cast. `BP_Door` implements a Blueprint Interface, `BPI_Interactable`, and the trace calls the interface on whatever it hits, so the player no longer needs to know which classes can be interacted with. The same lab adds switches that tell the door when to open through an Event Dispatcher. Keep your `BP_PlayerCharacter`, `IMC_Default` and `BP_CourseGameMode`; they carry forward unchanged.
