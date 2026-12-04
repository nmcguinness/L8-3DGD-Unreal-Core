---
title: "Lab 1 - Interactive Door"
doc-type: "lab"
module-code: "COMP I8015"
module-title: "3D Game Development"
programme: "BSc (Hons) in Computing in Games Development"
stage: 4
institution: "Dundalk Institute of Technology (DkIT)"
author: "Niall McGuinness"
prerequisites: ["01_blueprint_fundamentals.md"]
feeds_into: []
last-updated: "2026-11-26"
---

# Lab 1 - Interactive Door

## 1. Overview

You will build `BP_Door`, a door that swings open when the player walks into a trigger box and closes when they leave. The door is driven by a Timeline rather than Tick, and its open angle and speed are Instance Editable, so a level designer can tune each placed door without opening the graph.

---

## 2. What You Will Learn

| Skill | You can... |
|:------|:-----------|
| Build an Actor from components | Explain why `DoorMesh` sits under a `Hinge` Scene Component instead of directly under the root |
| Expose tuning values | Change `OpenAngle` and `OpenSpeed` on one placed door and leave the others unchanged |
| Respond to overlap events | Filter `On Component Begin Overlap` so only the player opens the door |
| Animate with a Timeline | Drive a rotation from a float track without using Event Tick |
| Debug a graph | Use a breakpoint and a watched value to find why a door that receives events does not move |

---

## 3. Before You Start

| Item | Check |
|:-----|:------|
| Engine version | Unreal Engine 5.9 is installed. `Help > About Unreal Editor` shows 5.9 |
| Project | The course project `UnrealCore` opens from `unreal/UnrealCore.uproject` without errors |
| Notes | You have read `01_blueprint_fundamentals.md`, Section 4 |
| Your folder | You work in `Content/Student/Lab01/`, with Blueprints in `Blueprints/`, levels in `Maps/` and extension work in `Extension/`, the same subfolders as the finished version in `Content/GD/Notes01/Lab01/`, which keeps its level in `Levels/`. The finished version is for comparison only; do not edit it |
| Default pawn | Pressing `Play` in any level gives you the template first person character. The project default game mode provides it, so you do not need to set a game mode |

---

## 4. Plan

Before you open the editor, sketch how the door decides when to move. The diagram below shows only what goes in and what comes out. On paper, fill in the middle: which events fire, what each one checks, and what drives the rotation each frame the door is moving.

```mermaid
flowchart LR
    accTitle: Lab 1 plan outline with the middle left for you to complete
    accDescr: Inputs on the left are the player entering the trigger, the player leaving the trigger and the level starting. The output on the right is the hinge rotation. The middle box is blank for you to design.
    A[Level starts] --> M[Your design]
    B[Player enters trigger] --> M
    C[Player leaves trigger] --> M
    M --> D[Hinge yaw between 0 and<br>OpenAngle]
```

Your plan is complete when it answers three questions:

1. What stops the door opening for something that is not the player?
2. What value goes from 0 to 1 while the door opens, and what turns it into an angle?
3. Where does `OpenSpeed` take effect?

Compare your plan with your neighbour's before Step 1.

---

## 5. Steps

### Step 1 - Create Your Folder and Level

You need a clean level so that nothing else in the project can open or block your door.

1. In the `Content Browser`, right-click `Content` and choose `New Folder`. Name it `Student`. Inside it, create a folder named `Lab01`, and inside that, folders named `Blueprints` and `Maps`. Each lab uses the same subfolders, so you always know where an asset belongs.
2. Open `Content/GD/Shared/Levels/Lvl_Lab`. It has a floor, lighting, a sky and a `Player Start`, and every lab starts from it.
3. Choose `File > Save Current Level As`, browse to `Content/Student/Lab01/Maps`, and name the level `Lvl_Lab01`. Saving a copy leaves the shared level unchanged for everyone else.

**Checkpoint:** press `Play`. You can walk around the floor as the first person character. Press `Esc` to stop.

### Step 2 - Create the Door Blueprint

A Blueprint class is a reusable template: every door you place later is an instance of this one class.

1. In `Content/Student/Lab01/Blueprints`, right-click empty space and choose `Blueprint Class`.
2. In `Pick Parent Class`, click `Actor`.
3. Name the asset `BP_Door` and double-click it to open the Blueprint Editor.

**Checkpoint:** the `Components` panel shows `DefaultSceneRoot`. The `Event Graph` tab shows three greyed-out nodes: `Event BeginPlay`, `Event ActorBeginOverlap` and `Event Tick`. Leave them; you use `Event BeginPlay` in Step 6, and the greyed nodes do nothing until something is connected to them.

### Step 3 - Add the Components

The engine cube pivots around its centre. A door must turn around its edge, so the mesh hangs off a separate `Hinge` component placed at the edge, and you rotate the hinge rather than the mesh.

1. In `Components`, select `DefaultSceneRoot`, click `Add`, and choose `Scene`. Name it `Hinge`.
2. Select `Hinge`, click `Add`, and choose `Static Mesh`. Name it `DoorMesh`. It appears indented under `Hinge`.
3. Select `DefaultSceneRoot` again, click `Add`, and choose `Box Collision`. Name it `Trigger`. It must sit under `DefaultSceneRoot`, not under `Hinge`, or the trigger would swing with the door.
4. Set these values in the `Details` panel for each component:

| Component | Property | Value |
|:----------|:---------|:------|
| `DoorMesh` | `Static Mesh` | `Cube`. In the asset picker, open the settings (cog) and tick `Show Engine Content`, then search `Cube` and pick the one in `/Engine/BasicShapes` |
| `DoorMesh` | `Location` | X `0`, Y `50`, Z `100` |
| `DoorMesh` | `Scale` | X `0.1`, Y `1`, Z `2` |
| `Trigger` | `Location` | X `0`, Y `50`, Z `100` |
| `Trigger` | `Box Extent` | X `150`, Y `100`, Z `100` |

The cube is 100 cm on each side, so this scale makes a door 10 cm thick, 100 cm wide and 200 cm tall. The Y offset of 50 moves the door so its edge sits on the hinge.

<!-- IMAGE: search "UE5 Blueprint Components panel Scene Component child Static Mesh hierarchy" -->

**Checkpoint:** in the `Viewport` tab, the door slab stands on the grid with one edge at the origin, and the trigger box surrounds it with 150 cm of space on each side. Click `Compile`, then `Save`.

### Step 4 - Add the Tuning Variables

Instance Editable variables are the designer's controls: each placed door can have its own values while sharing one graph.

1. In `My Blueprint`, click `+` next to `Variables`. Name the variable `OpenAngle` and set its type to `Float`.
2. In `Details`, tick `Instance Editable`, set `Category` to `Door`, and set `Tooltip` to `How far the door swings open, in degrees. Negative values swing the other way.`
3. Repeat for `OpenSpeed` (`Float`, `Instance Editable`, `Category` `Door`, `Tooltip` `Play rate of the open and close Timeline. 1 opens in one second, 2 in half a second.`).
4. Click `Compile`. The `Default Value` field only appears after the first compile.
5. Set `OpenAngle` default to `90` and `OpenSpeed` default to `1`.

**Checkpoint:** both variables are listed under a `Door` category with an open eye icon beside each name. Selecting `OpenAngle` shows `Default Value` `90.0`.

### Step 5 - Add the Timeline

A Timeline plays a curve over time and fires `Update` only while it is playing, so the door costs nothing while it is still.

1. In the `Event Graph`, right-click empty space, search `Add Timeline`, and choose it. Name the node `DoorTimeline`.
2. Double-click `DoorTimeline` to open the Timeline editor.
3. Click `+ Track` and choose `Add Float Track`. Name the track `Alpha`.
4. Set `Length` to `1.00`.
5. Shift-click on the curve twice to add two keys. Select each key and type its values in the `Time` and `Value` boxes: first key `Time` `0`, `Value` `0`; second key `Time` `1`, `Value` `1`.
6. Return to the `Event Graph` tab.

<!-- IMAGE: search "UE5 Timeline editor float track two keys Time Value fields" -->

**Checkpoint:** the curve rises in a straight line from 0 at the left to 1 at the right. Back in the graph, `DoorTimeline` has an `Alpha` output pin. In `Components`, a `DoorTimeline` entry has appeared.

### Step 6 - Apply the Speed at BeginPlay

`OpenSpeed` becomes the Timeline's play rate once, when the door spawns, so a designer's value on the placed door is used.

1. Drag `DoorTimeline` from `Components` into the graph to make a `Get DoorTimeline` node.
2. Drag from its output pin, search `Set Play Rate`, and choose the Timeline version.
3. Connect `Event BeginPlay` `then` to `Set Play Rate` `execute`.
4. Drag `OpenSpeed` from `My Blueprint` into the graph, choose `Get OpenSpeed`, and connect it to `New Rate`.

**Checkpoint:** `Event BeginPlay` is no longer greyed out. `Set Play Rate` has `Target` from `DoorTimeline` and `New Rate` from `OpenSpeed`.

### Step 7 - Open When the Player Enters

The trigger fires for anything that overlaps it, including the door's own mesh, so the event checks that the other actor is the player before playing.

1. In `Components`, select `Trigger`. In `Details`, scroll to `Events` and click `+` beside `On Component Begin Overlap`.
2. Right-click the graph, search `Get Player Pawn`, and add it. Leave `Player Index` at `0`.
3. Drag from the overlap node's `Other Actor` pin, search `==`, and choose `Equal (Object)`. Connect `Get Player Pawn` `Return Value` to its second input.
4. Drag from the overlap node's `then` pin and add a `Branch`. Connect the `==` result to `Condition`.
5. Connect `Branch` `True` to `DoorTimeline` `Play`.

`Play` continues from the Timeline's current position, so a door that is half closed opens again from where it is rather than snapping shut first.

**Checkpoint:** `On Component Begin Overlap (Trigger)` leads to `Branch`, and only `True` is connected, to `Play`.

### Step 8 - Close When the Player Leaves

Closing is the same check run backwards: `Reverse` plays the curve from its current position back to 0.

1. With `Trigger` selected, click `+` beside `On Component End Overlap`.
2. Repeat Step 7 items 2 to 4 for this event: a second `Get Player Pawn`, `Equal (Object)` and `Branch`.
3. Connect this `Branch` `True` to `DoorTimeline` `Reverse`.

**Checkpoint:** `DoorTimeline` has two inputs connected: `Play` from the first branch and `Reverse` from the second.

### Step 9 - Turn the Hinge on Update

Each `Update`, the Timeline's `Alpha` (0 to 1) is turned into an angle between 0 and `OpenAngle` and applied to the hinge.

1. Drag `Hinge` from `Components` into the graph to get `Get Hinge`. Drag from it and add `Set Relative Rotation`.
2. Connect `DoorTimeline` `Update` to `Set Relative Rotation` `execute`.
3. Right-click the graph and add `Lerp` (the float version, under `Math > Float`). Leave `A` at `0`. Connect `Get OpenAngle` to `B` and `DoorTimeline` `Alpha` to `Alpha`.
4. Drag from `Set Relative Rotation` `New Rotation` and add `Make Rotator`. Connect the `Lerp` `Return Value` to `Yaw`. Leave `Roll` and `Pitch` at `0`.
5. Click `Compile`, then `Save`.

**Checkpoint:** the compiler results panel shows no errors and no warnings. The `Compile` button shows a green tick.

### Step 10 - Place the Door and Test

1. Drag `BP_Door` from the `Content Browser` into `Lvl_Lab01`. Set its `Location` so the door stands on the floor a few metres in front of the `Player Start`.
2. Press `Play` and walk into the trigger, then walk back out.

**Checkpoint:** the door swings open over one second as you walk in, and swings closed when you walk out. If it swings towards you and blocks you, go to Step 11.

### Step 11 - Tune One Door Without Touching the Graph

This is the reason the variables are Instance Editable: the designer changes the placed door, not the class.

1. Select the placed door in the level. In `Details`, find the `Door` category.
2. Set `OpenAngle` to `-90` and `OpenSpeed` to `2`.
3. Place a second `BP_Door` and leave its values at the defaults.
4. Press `Play` and walk through both triggers.

**Checkpoint:** the first door opens the other way in half a second; the second door opens as before. The first door's changed values show a reset arrow in `Details`.

### Step 12 - Diagnose a Door That Will Not Open

A door that hears the player but does not move is the most common Timeline fault. This step plants that fault so you can practise finding it with the debugger rather than by guessing.

1. Open the Timeline editor for `DoorTimeline` and change the second key's `Value` from `1` to `0`. Compile and save.
2. Press `Play` and walk into the trigger.

Symptom: the door does not move, and nothing appears in the `Output Log`.

Diagnose it with the debugger. You decide where to break and what to watch; these are the tools:

- Select a node and press `F9` to toggle a breakpoint. The game pauses when execution reaches it.
- While paused, hover over a pin to see its current value.
- Right-click a pin and choose `Watch This Value` to keep it on screen.

Write down your hypothesis before you press `Play` again, then confirm or reject it. When you have found the cause, set the key's `Value` back to `1`, remove your breakpoints (`Debug > Delete All Breakpoints`), compile and save.

**Checkpoint:** you can state which node first showed the wrong value and why. After the fix, the door opens again.

---

## 6. Debugging and Pitfalls

| Symptom | Likely cause | How to confirm | Fix |
|:--------|:-------------|:---------------|:----|
| The door does not move, but the Timeline plays | The `Alpha` track's second key has `Value` 0 | Breakpoint on `Set Relative Rotation`; watch `Alpha` or the `Lerp` result. It stays 0 | Set the key at time 1 to `Value` 1 |
| Nothing happens at all | The overlap event is on the wrong component, or `Branch` `False` is connected instead of `True` | Breakpoint on the overlap event. If it never fires, check the event's title shows `(Trigger)` | Recreate the event from `Trigger` in `Details > Events`; connect `True` |
| The door opens at the start of play with nobody near it | The comparison is missing, so the door's own mesh inside the trigger counts as an overlap | Breakpoint on `Play`; hover `Other Actor`. It shows the door itself | Add the `Equal (Object)` check against `Get Player Pawn` |
| The door spins around its middle | `DoorMesh` is not under `Hinge`, or you rotate `DoorMesh` instead of `Hinge` | Check the indent in `Components` and the `Target` of `Set Relative Rotation` | Drag `DoorMesh` onto `Hinge`; target `Get Hinge` |
| The trigger swings with the door | `Trigger` is under `Hinge` | Check the indent in `Components` | Drag `Trigger` onto `DefaultSceneRoot` |
| No `Default Value` field for a new variable | The Blueprint has not been compiled since the variable was added | Look for the `Compile` button's question mark | Click `Compile`, then set the default |
| The door swings into the player | The door's positive yaw points towards the approach side | Watch which way it opens | Set `OpenAngle` to a negative value on that instance, or rotate the placed door 180 degrees |
| The door snaps open instead of easing | `Length` and the last key's `Time` disagree, or `OpenSpeed` is very large | Open the Timeline editor and check `Length` | Set `Length` to `1.00` with the last key at `Time` 1; keep `OpenSpeed` near 1 |

---

## 7. Production Checklist

| Requirement | Done |
|:------------|:-----|
| `BP_Door` compiles with no errors and no warnings | |
| Components: `Trigger` and `Hinge` under `DefaultSceneRoot`; `DoorMesh` under `Hinge` | |
| `OpenAngle` and `OpenSpeed` are Instance Editable, in the `Door` category, with tooltips | |
| The door is moved by a Timeline; `Event Tick` is unused | |
| Only the player pawn opens the door | |
| Two placed doors with different values behave differently | |
| The planted fault in Step 12 is removed and no breakpoints remain | |
| `BP_Door` is in `Content/Student/Lab01/Blueprints`, `Lvl_Lab01` in `Content/Student/Lab01/Maps`, and nothing in `Content/GD` has changed | |

---

## 8. Extension

1. **Sliding door.** Create `Content/Student/Lab01/Extension` and duplicate `BP_Door` into it as `BP_SlidingDoor`. Rename `Hinge` to `Slider`. Replace `OpenAngle` with a `Vector` variable `OpenOffset` (Instance Editable, default X `0`, Y `100`, Z `0`). Replace the rotation chain with `Lerp (Vector)` from (0, 0, 0) to `OpenOffset`, driven by the same `Alpha`, into `Set Relative Location` on `Slider`. Acceptance: the door slides 100 cm along its own width over one second and returns when you leave. Duplicating keeps the Timeline and its curve, so you do not rebuild them.
2. **Research: Timeline or Tick.** Build a second door that does the same motion in `Event Tick` instead of a Timeline. Place 50 of each in a level and compare them with the `stat game` console command while all the doors are closed. Acceptance: a short written comparison that quotes the numbers you measured and says which version you would ship and why.

---

## 9. Reflective Questions

1. You placed two doors from one class with different values. What would a designer have to do if `OpenAngle` were a hard-coded number in the graph instead, and how does that scale to 40 doors?
2. The trigger detects the door's own mesh. Name two other ways to stop that, and argue for one of them against the `Get Player Pawn` comparison you used.
3. The comparison with `Get Player Pawn` means only player 0 can open the door. When would that be the wrong rule in a game you know, and what would you check instead?
4. In Step 12 the events fired but the door did not move. Which node would you break on first next time, and why does that split the problem in half?

---

## 10. How This Builds

Lab 2 replaces walking into the trigger with looking at the door and pressing an Interact input. The player character will find the door with a line trace and cast to `BP_Door` to open it. That cast is a deliberate flaw: Lab 3 removes it with a Blueprint Interface. Keep your `BP_Door`; if yours is unfinished, Lab 2 starts from the finished version in `Content/GD/Notes01/Lab01/Blueprints` and `Content/GD/Notes01/Lab01/Levels`.
