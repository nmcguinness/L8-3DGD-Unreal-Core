---
title: "Lab 3 - Interface and Dispatcher Puzzle"
doc-type: "lab"
module-code: "COMP I8015"
module-title: "3D Game Development"
programme: "BSc (Hons) in Computing in Games Development"
stage: 4
institution: "Dundalk Institute of Technology (DkIT)"
author: "Niall McGuinness"
prerequisites: ["03_communication_and_decoupling.md", "lab_2_player_and_interaction_trace.md"]
feeds_into: []
last-updated: "2026-11-27"
---

# Lab 3 - Interface and Dispatcher Puzzle

## 1. Overview

You will remove the cast from last week's Interact trace and replace it with a Blueprint Interface, so the player can use anything that implements `BPI_Interactable` without knowing its class. You will then build `BP_Switch`, which announces each change through an Event Dispatcher, and change `BP_Door` to listen to two switches and open only when both are on. The result is a two-switch door puzzle with no casts between gameplay actors.

---

## 2. What You Will Learn

| Skill | You can... |
|:------|:-----------|
| Define an interface | Create `BPI_Interactable` and explain why `Interact` becomes an event and `GetPrompt` a function |
| Call through an interface | Send `Interact` to whatever the trace hit, and say what happens when the target does not implement it |
| Remove a hard reference | Show in the Reference Viewer that `BP_PlayerCharacter` no longer depends on `BP_Door` |
| Broadcast with a dispatcher | Give `BP_Switch` an `OnSwitchToggled` dispatcher and call it after each change |
| Listen to several senders | Bind the door to every switch in an array at `Event BeginPlay` |
| Debug event flow | Use a breakpoint in a bound event to find why a door opens too early |

---

## 3. Before You Start

| Item | Check |
|:-----|:------|
| Engine version | Unreal Engine 5.9 |
| Lab 2 | Your `BP_Door`, `BP_PlayerCharacter` and `BP_CourseGameMode` are in `Content/Student/Lab02/Blueprints`, `Lvl_Lab02` is in `Content/Student/Lab02/Maps`, and `IMC_Default` and the three Input Actions are in `Content/Student/Lab02/Input`. If they are not finished, copy the same assets from the matching folders in `Content/GD/Notes02/Lab02` instead |
| Notes | You have read `03_communication_and_decoupling.md`, Section 4 |
| Your folder | You work in `Content/Student/Lab03`, with Blueprints in `Blueprints/`, the interface in `Interfaces/`, levels in `Maps/` and extension work in `Extension/`. The finished version in `Content/GD/Notes03/Lab03` uses the same subfolders, with its level in `Levels/`, and is for comparison only. Its interface is in `Content/GD/Shared/Interfaces`, because Labs 3 and 4 both use it |
| Same-named assets | `BP_Door` and `BP_PlayerCharacter` now exist in several folders. When a list offers several, hover each entry and pick the one in `Content/Student/Lab03` |

---

## 4. Plan

Before you open the editor, draw two diagrams on paper.

1. A sequence diagram for one press of `E` on a switch, from the trace hitting the switch to the door deciding whether to open. Use the participants below.
2. A dependency sketch: an arrow from each Blueprint to every Blueprint or interface it names. When you are done, no arrow should run between `BP_PlayerCharacter` and `BP_Door`.

```mermaid
sequenceDiagram
    accTitle: Lab 3 plan outline with the messages left for you to complete
    accDescr: Four participants from left to right are BP_PlayerCharacter, BPI_Interactable, BP_Switch and BP_Door. The messages from one Interact press to the door's decision are left for you to draw.
    participant P as BP_PlayerCharacter
    participant I as BPI_Interactable
    participant S as BP_Switch
    participant D as BP_Door
    Note over P,D: Your messages from the trace hit to the door's decision
```

Your plan is complete when it answers three questions:

1. Which Blueprint decides that a switch has changed, and which decides whether the door opens?
2. When does the door start listening to the switches, and what tells it which switches to listen to?
3. What happens when the trace hits the door itself?

---

## 5. Steps

### Step 1 - Copy Last Week's Assets

Copying keeps Lab 2 working while you change the door and the player for Lab 3. The input assets do not change, so they stay in `Content/Student/Lab02/Input`.

1. Create the folder `Content/Student/Lab03` with subfolders `Blueprints`, `Interfaces` and `Maps`.
2. Duplicate `BP_Door`, `BP_PlayerCharacter` and `BP_CourseGameMode` from `Content/Student/Lab02/Blueprints` into `Content/Student/Lab03/Blueprints`, keeping the names. Duplicate `Lvl_Lab02` from `Content/Student/Lab02/Maps` into `Content/Student/Lab03/Maps` as `Lvl_Lab03`.
3. Open `Content/Student/Lab03/Blueprints/BP_CourseGameMode` and set `Default Pawn Class` to `Content/Student/Lab03/Blueprints/BP_PlayerCharacter`. Compile and save.
4. Open `Lvl_Lab03`. In `Window > World Settings`, set `GameMode Override` to `Content/Student/Lab03/Blueprints/BP_CourseGameMode`.
5. Delete the door from the level and drag in `Content/Student/Lab03/Blueprints/BP_Door` in its place. Save the level.

**Checkpoint:** press `Play`. You walk and look as in Lab 2, and `E` on the door still toggles it. Hovering the placed door's name in `Details` shows `/Game/Student/Lab03/Blueprints/BP_Door`.

### Step 2 - Create the Interface

An interface is a list of function signatures with no bodies. Any class can promise to implement it, and callers can use it without knowing the class.

1. In `Content/Student/Lab03/Interfaces`, right-click and choose `Blueprint > Blueprint Interface`. Name it `BPI_Interactable` and open it.
2. Rename the default function to `Interact`. In `Details`, add an input named `Interactor` of type `Pawn` (`Object Reference`).
3. Click `+ Function` (or `Add Function`) and name it `GetPrompt`. Add an output named `Prompt` of type `Text`.
4. Compile and save.

<!-- IMAGE: search "UE5 Blueprint Interface editor function inputs outputs" -->

**Checkpoint:** `My Blueprint` lists two functions, `Interact` and `GetPrompt`. The interface graphs have no nodes to add: an interface has no bodies.

### Step 3 - Build the Switch Actor

The switch is a box with a lever on top. The lever hangs from a pivot so you can tilt it without moving the box, the same idea as the door's hinge.

1. In `Content/Student/Lab03/Blueprints`, create a `Blueprint Class` with parent `Actor`. Name it `BP_Switch` and open it.
2. Add components and set them as in the table. `Lever` must be under `LeverPivot`; the others under `DefaultSceneRoot`.

| Component | Type | Parent | Settings |
|:----------|:-----|:-------|:---------|
| `Base` | `Static Mesh` | `DefaultSceneRoot` | Engine `Cube`; `Location` Z `60`; `Scale` X `0.3`, Y `0.3`, Z `1.2` |
| `LeverPivot` | `Scene` | `DefaultSceneRoot` | `Location` Z `120` |
| `Lever` | `Static Mesh` | `LeverPivot` | Engine `Cylinder`; `Location` Z `25`; `Scale` X `0.08`, Y `0.08`, Z `0.5` |

3. Compile and save.

**Checkpoint:** the `Viewport` shows a 120 cm box with a thin rod standing on top. Both meshes use `BlockAllDynamic`, so the Interact trace will stop on them.

### Step 4 - Add the Switch State and Lever Function

One function updates the lever, and both the Construction Script and the Interact event use it, so the lever in the editor always matches `bIsOn`.

1. Add a `Boolean` variable `bIsOn`: `Instance Editable`, `Category` `Switch`, `Tooltip` `True while the switch is on. Set on a placed switch to choose its starting state.`
2. Add a `Float` variable `LeverAngle`: `Category` `Switch`, `Tooltip` `How far the lever tilts from upright, in degrees, for on and off.` Compile, then set its default to `30`.
3. Add a function `UpdateLever`. Inside it:
   - add `Set Relative Rotation` with `Target` `LeverPivot`;
   - add `Make Rotator` into `New Rotation`, with `Roll` and `Yaw` at `0`;
   - add a `Select` node into `Pitch`, with `Index` from `Get bIsOn`, `True` from `Get LeverAngle`, and `False` from `Get LeverAngle` passed through a negate (search `-` from the float pin, or multiply by `-1`).
4. Open the `Construction Script` and connect it to a call to `UpdateLever`.
5. Compile and save.

**Checkpoint:** drag `BP_Switch` into `Lvl_Lab03`. The lever leans one way. Tick `bIsOn` in the placed switch's `Details`: the lever leans the other way at once, without pressing `Play`.

### Step 5 - Implement the Interface on the Switch

Adding the interface is the switch's promise that `Interact` and `GetPrompt` work on it.

1. In `BP_Switch`, open `Class Settings`. Under `Interfaces`, click `Add` and choose `BPI_Interactable` from `Content/Student/Lab03/Interfaces`. Compile.
2. In `My Blueprint`, under `Interfaces`, double-click `GetPrompt`. Set the `Return Node` `Prompt` to `Use switch`.
3. Compile and save.

`GetPrompt` has an output, so it opens as a function. `Interact` has none, so it is implemented as an event in the next step. Nothing calls `GetPrompt` yet; Week 5's HUD will.

**Checkpoint:** `Class Settings > Interfaces` lists `BPI_Interactable`, and `GetPrompt` shows a return value of `Use switch`.

### Step 6 - Announce Each Change

The switch does not know who cares about it. It changes its own state, then calls a dispatcher, and anything that has bound to the dispatcher is told.

1. In `My Blueprint`, click `+` beside `Event Dispatchers`. Name it `OnSwitchToggled`. In `Details`, add an input `bNowOn` of type `Boolean`.
2. In the `Event Graph`, right-click, search `Event Interact`, and add the interface event.
3. From it, add `Set bIsOn` fed by `NOT` of `Get bIsOn`.
4. Then call `UpdateLever`.
5. Then drag `OnSwitchToggled` into the graph, choose `Call`, and feed `bNowOn` from `Get bIsOn`.
6. Compile and save.

**Checkpoint:** the `Event Graph` has one chain: `Event Interact` to `Set bIsOn` to `UpdateLever` to `Call OnSwitchToggled`. It compiles with no errors and no warnings.

### Step 7 - Replace the Cast in the Player's Trace

This is the refactor at the centre of the week: the player stops asking "is this a door?" and asks "can this be interacted with?".

1. Open `Content/Student/Lab03/Blueprints/BP_PlayerCharacter` and find the `IA_Interact` chain.
2. Delete `Cast To BP_Door` and `Toggle Door`.
3. Drag from `Break Hit Result` `Hit Actor`, search `Interact`, and choose `Interact (Message)` from `BPI_Interactable`.
4. Connect `Branch` `True` to it. Right-click empty space, add `Get a reference to self`, and connect it to `Interactor`.
5. Compile and save.
6. In the `Content Browser`, right-click `BP_PlayerCharacter` and choose `Reference Viewer`.

**Checkpoint:** the chain is `IA_Interact` `Started`, `Line Trace By Channel`, `Branch`, `Interact (Message)`, with no cast. The `Reference Viewer` shows `BP_PlayerCharacter` depending on `BPI_Interactable` and the input assets, and not on any `BP_Door`.

### Step 8 - Strip the Door's Toggle

The door will no longer be told to toggle; it will decide for itself from its switches. Its Timeline stays.

1. Open `Content/Student/Lab03/Blueprints/BP_Door`.
2. Delete `ToggleDoor`, its `Set bIsOpen`, `NOT`, the `Get bIsOpen` nodes and the `Branch`. Do not delete `DoorTimeline`: deleting the Timeline node deletes its track and the `DoorTimeline` component.
3. Add a variable `Switches` of type `BP_Switch` (`Object Reference`), pick the one in `Content/Student/Lab03/Blueprints`, and change its container to `Array` (the icon beside the type). Tick `Instance Editable`. Set `Category` to `Door` and `Tooltip` to `The switches that must all be on for this door to open. Pick placed switches in the level.`
4. Compile and save.

**Checkpoint:** the `DoorTimeline` node is still there with `Update` connected to `Set Relative Rotation`, and its `Play` and `Reverse` inputs are now unconnected. `Switches` shows an array icon in `My Blueprint`.

### Step 9 - Ask Every Switch

The door does not trust any single message. Whenever anything changes, it checks all its switches.

1. Add a function `AreAllSwitchesOn`. In `Details`, tick `Pure` and `Const`, set `Tooltip` to `True when the door has at least one switch and every switch is on.`, and add an output `bAllOn` (`Boolean`).
2. Inside it:
   - add a `Branch` with `Condition` from `Is Empty` on `Get Switches`; `True` goes to a `Return Node` with `bAllOn` unticked;
   - from `False`, add `For Each Loop` over `Get Switches`;
   - in `Loop Body`, add a `Branch` on `NOT` of the `Array Element`'s `bIsOn` (drag from `Array Element` and search `Get bIsOn`); `True` goes to a `Return Node` with `bAllOn` unticked;
   - from `Completed`, add a `Return Node` with `bAllOn` ticked.
3. Compile and save.

An empty array returns false so that a door with no switches assigned stays shut rather than opening on the first event.

**Checkpoint:** `AreAllSwitchesOn` appears in `My Blueprint` with a green (pure) icon and no execution pins when you drag it into the `Event Graph`.

### Step 10 - Listen to the Switches

Binding is how the door subscribes to each switch's dispatcher. It must happen once, at `Event BeginPlay`, before anyone presses a switch.

1. In the `Event Graph`, after `Set Play Rate` on `Event BeginPlay`, add `For Each Loop` over `Get Switches`.
2. From `Array Element`, search `Bind Event to On Switch Toggled` and add it, connected to `Loop Body`.
3. Drag from the bind node's red `Event` pin and choose `Add Custom Event`. Name it `HandleSwitchToggled`. It gets a `bNowOn` input to match the dispatcher.
4. From `HandleSwitchToggled`, add `Set bIsOpen` with the value from `AreAllSwitchesOn`.
5. Add a `Branch` with `Condition` from `NOT` of `Get bIsOpen`. Connect `True` to `DoorTimeline` `Reverse` and `False` to `DoorTimeline` `Play`.
6. Compile and save.

`bNowOn` is left unconnected on purpose: one switch turning on does not mean the door should open.

**Checkpoint:** `Event BeginPlay` runs `Set Play Rate`, then `For Each Loop` with `Bind Event to On Switch Toggled` in its body. `HandleSwitchToggled` leads to `Set bIsOpen`, a `Branch`, and the Timeline's `Reverse` and `Play`. No errors, no warnings.

### Step 11 - Build the Puzzle

1. In `Lvl_Lab03`, place two `BP_Switch` actors from `Content/Student/Lab03/Blueprints` on either side of the path to the door. In the `Outliner`, rename them `Switch_A` and `Switch_B`.
2. Select the door. In `Details`, under `Door`, click `+` on `Switches` twice and set the elements to `Switch_A` and `Switch_B` (use the drop-down or the eyedropper).
3. Save the level and press `Play`.

**Checkpoint:** use `Switch_A`: its lever flips and the door stays shut. Use `Switch_B`: the door opens. Use `Switch_A` again: the door closes. Press `E` while looking at the door itself: nothing happens, and nothing appears in the `Output Log`.

### Step 12 - Diagnose a Door That Opens Too Early

This step plants a level set-up fault, the kind that a graph review cannot find.

1. Select the door, and in `Switches` remove `Switch_B` so only `Switch_A` is listed. Save.
2. Press `Play`, use `Switch_A` only.

Symptom: the door opens after one switch, and `Switch_B` no longer affects it.

Diagnose it with the debugger. You choose where to break and what to watch:

- Set a breakpoint (`F9`) on `HandleSwitchToggled` or inside `AreAllSwitchesOn`.
- While paused, hover `Switches` to see its length and contents, and hover `bAllOn` at each `Return Node`.
- In the Blueprint editor's debug object selector, choose the placed door so the values are that instance's.

Write down your hypothesis before you press `Play` again. When you have the cause, restore `Switch_B` to `Switches`, remove your breakpoints, and save.

**Checkpoint:** you can state which value showed the fault, and why the door's graph was correct all along.

---

## 6. Debugging and Pitfalls

| Symptom | Likely cause | How to confirm | Fix |
|:--------|:-------------|:---------------|:----|
| `E` on a switch does nothing | `BP_Switch` does not implement `BPI_Interactable`, or `Event Interact` is missing | `Class Settings > Interfaces`; breakpoint on `Event Interact` | Add the interface, compile, add `Event Interact` |
| `E` on a switch does nothing, the switch implements the interface | The player still calls the Week 2 path, or uses a different `BPI_Interactable` | Breakpoint on `Interact (Message)` in the player; check it is reached | Use the message node from `Content/Student/Lab03/Interfaces/BPI_Interactable`; check the game mode uses the Week 3 player |
| The lever moves but the door never reacts | The door was not bound, or `Switches` is empty | Breakpoint on `Bind Event to On Switch Toggled`; it is never reached | Assign the switches on the placed door |
| The door opens after one switch | `Switches` lists only one switch | Breakpoint in `AreAllSwitchesOn`; hover `Switches` | Add every switch to `Switches` |
| The door never opens | `AreAllSwitchesOn` returns from the wrong branch, or `Play` and `Reverse` are swapped | Breakpoint on each `Return Node`; hover `bAllOn` | Match Step 9 and Step 10 |
| `DoorTimeline` disappeared | The Timeline node was deleted with the old toggle chain | `Components` no longer lists `DoorTimeline` | Undo, or rebuild the Timeline as in Lab 1 Step 5 |
| The lever in the editor does not match `bIsOn` | The Construction Script does not call `UpdateLever` | Toggle `bIsOn` on a placed switch and watch | Connect the Construction Script to `UpdateLever` |
| `Bind Event` refuses the custom event | The event's inputs do not match the dispatcher | The bind node shows a signature error | Delete the event and recreate it from the bind node's `Event` pin |

---

## 7. Production Checklist

| Requirement | Done |
|:------------|:-----|
| `BPI_Interactable` (in `Content/Student/Lab03/Interfaces`) and `BP_Switch`, `BP_Door`, `BP_PlayerCharacter` and `BP_CourseGameMode` (in `Content/Student/Lab03/Blueprints`) compile with no errors and no warnings | |
| `BP_PlayerCharacter` has no `Cast To` node and the `Reference Viewer` shows no dependency on `BP_Door` | |
| `BP_Switch` implements `BPI_Interactable` and calls `OnSwitchToggled` after each change | |
| `BP_Door` binds to every element of `Switches` at `Event BeginPlay` and opens only when `AreAllSwitchesOn` is true | |
| The placed door lists both switches; the planted fault from Step 12 is removed | |
| No breakpoints remain | |

---

## 8. Extension

1. **Timed switch.** In `Content/Student/Lab03/Extension`, create `BP_TimedSwitch` as a child of `BP_Switch` (`Blueprint Class`, parent `BP_Switch`). Add an Instance Editable `Float` `ResetDelay` (default `3`). Override `Event Interact`: call the parent's `Interact` (right-click the event and choose `Add Call to Parent Function`), then if `bIsOn` is true, wait with `Retriggerable Delay` for `ResetDelay`, and if it is still on, call the parent's `Interact` again. Replace `Switch_B` with a timed switch. Acceptance: the door opens only if you reach `Switch_A` within three seconds of using the timed switch, and closes again when the timed switch resets.
2. **Research: binding lifetime.** Destroy one switch during play (for example from the Level Blueprint after a key press, for this experiment only) and observe what the door does next time the other switch is used. Research what happens to a binding when the sender or the listener is destroyed, and when you would call `Unbind Event` explicitly. Acceptance: a short note with your observation, the rule you found, and one place in your group game where an unbind is needed.

---

## 9. Reflective Questions

1. The player no longer depends on `BP_Door`, but `BP_Door` depends on `BP_Switch`. Is that a problem? Argue from who changes which asset in your team and how often.
2. The door ignores `bNowOn` and asks every switch instead. Compare that with keeping a count of switches that are on. Which is easier to get wrong, and how would you test each?
3. Pressing `E` on the door does nothing and reports nothing. When is that silent behaviour what you want, and when would you rather see a warning?
4. Name three actors in your group game that should implement `BPI_Interactable`, and one that is often made interactable but should not be.

---

## 10. How This Builds

Week 4 adds an inventory component and items defined as Data Assets. Pickups will implement the same `BPI_Interactable`, so the player's trace picks them up without any change, and a locked door will ask the interactor's inventory for a key instead of reading switches. The `Interactor` input you added in Step 2 is how that door will find the inventory. `GetPrompt` gets its first caller in Week 5, when the HUD shows the prompt for whatever the player is looking at.
