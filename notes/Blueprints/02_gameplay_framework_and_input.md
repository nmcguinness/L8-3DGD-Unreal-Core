---
title: "02 - Gameplay Framework and Input"
doc-type: "note"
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

# 02 - Gameplay Framework and Input

Lab: [Lab 2 - Player and Interaction Trace](../../labs/Blueprints/lab_2_player_and_interaction_trace.md)

## Key Concepts

1. **Every framework class has one job** - the game mode sets rules, the controller carries the player's will, the pawn is the body.
2. **Lifetime decides location** - put data in the class that lives exactly as long as the data must.
3. **Possession is a link, not ownership** - a controller drives a pawn, and can let go of it and drive another.
4. **Actions describe intent, not keys** - `IA_Interact` means "interact"; which key does it is the mapping's business.
5. **Modifiers shape values, triggers decide when** - a modifier changes the number; a trigger decides whether the action fires.
6. **A mapping context is a layer** - add and remove contexts to change what the keys do, with priority deciding conflicts.
7. **Collision is a pair of responses** - whether two things block, overlap or ignore depends on both objects' settings.
8. **A trace is a question to the physics scene** - it returns what was hit, where, and how far along the line.
9. **Start the trace where the player looks** - the camera, not the actor's centre, is the player's point of view.
10. **A cast is a dependency** - casting to a class works, but the caller now needs that class to exist and to be the right one.

---

## 1. Framing Question

Where should this logic live?

Vevox poll: "Your player picks up a key in level 1 and needs it in level 2. Which class would you store it in?"

---

## 2. What You Will Learn

| Skill | You can... |
|:------|:-----------|
| Name the framework roles | State the role, lifetime and owner of each gameplay framework class |
| Place logic | Choose the class a given piece of logic or data belongs in, and justify it from lifetime |
| Possess a pawn | Make a game mode spawn your pawn and explain what possession links |
| Build Enhanced Input | Create actions, a mapping context, modifiers and triggers for a control scheme |
| Read collision settings | Predict whether two objects block, overlap or ignore each other |
| Trace | Build a line trace from the camera and use its Hit Result |
| Recognise a cast's cost | Explain what a cast commits the caller to |

---

## 3. Why This Matters

Most group game Blueprints that become hard to change have the same root cause: logic in the wrong class. Score kept in a pawn that is destroyed on death, input bound in a level, a door that knows about the player class. Each works on the day it is written and costs time every week afterwards. The gameplay framework gives you a place for each kind of logic; using it means a teammate can guess where something lives without asking.

Enhanced Input matters for the same reason. Rebinding keys, adding gamepad support or switching controls inside a vehicle is a data change in a mapping context, not a rewrite of the character graph.

---

## 4. Core Ideas

### 4.1 The Framework Classes

The **gameplay framework** is the set of classes the engine creates and connects when a level starts.

| Class | Role | Lifetime | One per |
|:------|:-----|:---------|:--------|
| **Game Mode** | Rules: which classes to spawn, when a player joins, when the match ends | One level | Level, on the server only |
| **Game State** | Shared state everyone can read: time remaining, phase, team scores | One level | Level, copied to every client |
| **Player Controller** | The player's will: reads input, owns the camera view and the HUD | One level | Player |
| **Pawn** | A body that can be possessed and moved | Until destroyed | Body in the world |
| **Character** | A pawn with a capsule, a skeletal mesh and walking, jumping and falling movement | Until destroyed | Body in the world |
| **Player State** | Per-player data others can see: name, score, team | One level | Player |
| **Game Instance** | Data and services that survive level changes | Whole run of the game | Running game |
| **HUD** | A canvas for drawing over the view; mostly replaced by UMG widgets | One level | Player Controller |

Lifetime is the deciding column. A key carried from level 1 to level 2 cannot live in the Character (destroyed on level change) or the Player Controller (recreated on level change); it lives in the Game Instance, or in a save object it manages. Week 5 returns to the Game State and Game Instance as service access points.

### 4.2 Who Creates Whom

```mermaid
flowchart TD
    accTitle: Creation order of the gameplay framework when a level starts
    accDescr: The Game Instance exists before any level. When a level loads, its Game Mode is created and spawns the Game State. When a player joins, the Game Mode spawns a Player Controller and a Player State for them, then spawns the Default Pawn Class and the Player Controller possesses it.
    GI[Game Instance - whole<br>game] --> W[Level loads]
    W --> GM[Game Mode]
    GM --> GS[Game State]
    GM --> PC[Player Controller]
    GM --> PS[Player State]
    GM --> P[Default Pawn Class]
    PC -->|possesses| P
```

The game mode reads its class settings (`Default Pawn Class`, `Player Controller Class`, `Game State Class` and so on) to decide what to spawn. A level's `World Settings > GameMode Override` chooses the game mode for that level only; `Project Settings > Maps and Modes` sets the default for levels without an override. In this course each week's end map uses an override, so the project default never changes.

### 4.3 Possession

**Possession** links one controller to one pawn. While possessed, the pawn receives the controller's movement and rotation requests, and `Get Controller` on the pawn returns that controller.

The link can change. On death, the controller can unpossess the destroyed pawn and possess a new one; entering a vehicle, it can possess the vehicle. Anything that must survive those changes (the player's score, their input layer for on-foot controls, their camera settings) belongs on the controller or the player state, not the pawn.

A pawn reaches its controller at `Event BeginPlay` in a single-player game, which is why Lab 2 registers the input mappings there. The trade-off is that the pawn now does a controller's job; Reflective Question 1 in Lab 2 asks you to weigh it.

### 4.4 Enhanced Input: Actions and Mapping Contexts

**Enhanced Input** is the default input system in Unreal Engine 5. It separates three things that older systems mixed:

| Asset | Holds |
|:------|:------|
| **Input Action** (`IA_`) | What the player wants to do, and the kind of value it carries: `Digital (bool)`, `Axis1D`, `Axis2D` or `Axis3D` |
| **Input Mapping Context** (`IMC_`) | Which keys drive which actions, with modifiers and triggers per key |
| Enhanced Input Local Player Subsystem | The live list of contexts for one local player, each with a priority |

A Blueprint responds with an **Enhanced Input event** for an action, which has several execution outputs:

| Output | Fires |
|:-------|:------|
| `Started` | The first frame the action's triggers begin to pass |
| `Triggered` | Every frame the action is firing, including the first |
| `Ongoing` | While a trigger is in progress but has not fired yet, such as a hold not yet long enough |
| `Canceled` | When an in-progress trigger stops before firing |
| `Completed` | The frame the action stops firing |

Movement uses `Triggered`, because it must apply every frame the key is held. Interact uses `Started`, because one press should toggle the door once.

A **mapping context** only takes effect once it is added to the player's subsystem with `Add Mapping Context`. Several contexts can be active at once; where two map the same key, the one with the higher **priority** wins. This lets you add a "vehicle" or "menu" layer over the default controls and remove it again, without touching the default context.

### 4.5 Modifiers and Triggers

A key produces a raw value: 1 on X for a pressed key, X and Y for the mouse or a stick. A **modifier** changes that value before the action sees it. A **trigger** decides whether the action fires at all.

| Modifier | Effect | Used in Lab 2 |
|:---------|:-------|:--------------|
| `Swizzle Input Axis Values` | Reorders axes; `YXZ` moves X to Y | `W` and `S`, so they drive the forward axis |
| `Negate` | Flips the sign of chosen axes | `S` and `A` for backward and left; mouse Y so up looks up |
| `Dead Zone` | Ignores small stick movements | Gamepad sticks (Extension) |
| `Scalar` | Multiplies the value | Not used; sensitivity settings |

```mermaid
flowchart LR
    accTitle: How the S key becomes a backward movement value
    accDescr: Pressing S gives the raw value X equals 1. The Swizzle modifier moves it to Y equals 1. The Negate modifier makes it Y equals minus 1. IA_Move receives the vector 0, minus 1, and the character moves backward.
    K[S pressed - X is 1] --> SW[Swizzle YXZ - Y is 1]
    SW --> N[Negate - Y is -1]
    N --> A[IA_Move receives 0, -1]
    A --> M[Add Movement Input<br>backward]
```

With no trigger on a mapping, the action fires while the key is held. Triggers such as `Hold`, `Tap`, `Pressed` and `Released` change that, for example "fire only after the key is held for half a second".

### 4.6 Legacy Input as a Fallback

The **Legacy Input** system defines Action Mappings and Axis Mappings by name in `Project Settings > Input`, and Blueprints respond with `InputAction` and `InputAxis` events. It has no separate action assets, no per-key modifiers, and no context layers, so remapping or layering controls means editing graphs.

You will meet it in older tutorials, marketplace content and some group projects. Recognise it by `InputAction` or `InputAxis` event nodes and by mappings in Project Settings rather than `IMC_` assets. When converting, create one Input Action per Legacy mapping, add the keys to a mapping context, and replace each event; do not have both systems respond to the same key, because both will fire.

### 4.7 Collision: Channels, Responses, Overlap and Hit

Every primitive component has an **object type** (such as `WorldStatic`, `WorldDynamic`, `Pawn`) and a **response** to each **collision channel**: `Ignore`, `Overlap` or `Block`. Two components interact according to the weaker of their two responses to each other.

| Component A response to B | Component B response to A | Result |
|:--------------------------|:--------------------------|:-------|
| Block | Block | They collide; a moving one stops and can report a **hit** |
| Block | Overlap | They overlap; overlap events fire if both have `Generate Overlap Events` on |
| Overlap | Overlap | They overlap |
| Any | Ignore | Nothing happens |

A **collision preset** is a named set of responses, such as `BlockAllDynamic` (used by the door mesh) or `OverlapAllDynamic` (used by the Lab 1 trigger). **Trace channels**, such as `Visibility` and `Camera`, exist only for traces: they are questions you ask, not object types things are.

The Lab 1 door used overlap: a box that reports when something enters it. Lab 2 uses a trace against blocking geometry: the door mesh blocks `Visibility`, so a `Visibility` trace stops on it.

### 4.8 Line Traces and Hit Results

A **line trace** tests a straight line from `Start` to `End` against the physics scene. `Line Trace By Channel` stops at the first component that blocks the chosen trace channel and returns `true` with a **Hit Result**; it returns `false` if nothing blocks the line.

```mermaid
flowchart LR
    accTitle: The Lab 2 interaction trace
    accDescr: The camera's world location is the start. The end is the start plus the camera's forward vector multiplied by InteractRange. Line Trace By Channel on Visibility returns a Hit Result. Break Hit Result gives Hit Actor, which is cast to BP_Door, and ToggleDoor is called.
    C[Camera world location] --> T[Line Trace By Channel -<br>Visibility]
    F[Camera forward times<br>InteractRange] --> E[End = start + offset]
    C --> E
    E --> T
    T -->|Out Hit| B[Break Hit Result]
    B -->|Hit Actor| X[Cast To BP_Door]
    X --> D[ToggleDoor]
```

The Hit Result's most used fields:

| Field | Meaning |
|:------|:--------|
| `Hit Actor` | The actor that owns the blocking component |
| `Hit Component` | The specific component that was hit |
| `Location` and `Impact Point` | Where the line stopped and where it touched the surface |
| `Impact Normal` | The surface direction at the hit, for decals or bounce |
| `Distance` | How far along the line the hit was |

`Draw Debug Type` draws the trace in the level: red up to the hit, green beyond it. It is the fastest way to answer "what did the trace hit?" and should be set back to `None` before you move on. `Ignore Self` is on by default, so the trace does not stop on the player's own capsule.

### 4.9 Where Logic Should Live

The framing question has a working answer: put each responsibility in the class whose role and lifetime match it. This is **separation of concerns**.

| Responsibility | Class | Why |
|:---------------|:------|:----|
| Which pawn to spawn, win and lose rules | Game Mode | Rules for this level, held in one place |
| Time left, current phase | Game State | Shared, level-long, readable by everyone |
| Input layers, camera, pause menu | Player Controller | Belongs to the player, survives pawn changes |
| Moving, aiming, tracing for interactables | Pawn or Character | Needs the body's position and facing |
| How a door opens | The door | Only the door knows its hinge and Timeline |
| Inventory carried between levels | Game Instance (or its save) | The only class that survives a level change |

Lab 2 follows this for the door: the player decides when to interact, the door decides what opening means. It breaks it in one place on purpose: the player casts to `BP_Door`, so the player's class now depends on the door's class. Every new interactable would need another cast. Week 3 replaces the cast with an interface.

---

## 5. Worked Example

The demo adds sprint to the Lab 2 character as a second input layer, then draws the interaction trace. The finished assets are in `Content/GD/Notes02/Demo/`: `IA_Sprint`, `IMC_Sprint`, `BP_DemoCharacter`, `BP_DemoGameMode` and `Lvl_Notes02`.

### 5.1 A Second Mapping Context

1. Create `IA_Sprint` (`Digital (bool)`).
2. Create `IMC_Sprint` with `IA_Sprint` mapped to `Left Shift` and `Gamepad Left Thumbstick Button`.
3. Duplicate `BP_PlayerCharacter` as `BP_DemoCharacter`. Add two `Float` variables in category `Movement`: `WalkSpeed` (600) and `SprintSpeed` (1000).
4. At `Event BeginPlay`, set `Character Movement` `Max Walk Speed` to `WalkSpeed`, then add both contexts: `IMC_Default` at priority `0` and `IMC_Sprint` at priority `1`.

```mermaid
flowchart LR
    accTitle: BP_DemoCharacter BeginPlay and sprint handling
    accDescr: BeginPlay sets Max Walk Speed to WalkSpeed, casts the controller to PlayerController, and adds IMC_Default at priority 0 and IMC_Sprint at priority 1. IA_Sprint Started sets Max Walk Speed to SprintSpeed. IA_Sprint Completed sets it back to WalkSpeed.
    BP[Event BeginPlay] --> W1[Set Max Walk Speed to<br>WalkSpeed]
    W1 --> PC[Cast To PlayerController]
    PC --> A0[Add Mapping Context<br>IMC_Default priority 0]
    A0 --> A1[Add Mapping Context<br>IMC_Sprint priority 1]
    S[IA_Sprint Started] --> SS[Set Max Walk Speed to<br>SprintSpeed]
    C[IA_Sprint Completed] --> SW[Set Max Walk Speed to<br>WalkSpeed]
```

5. Add the `IA_Sprint` event. From `Started`, set `Max Walk Speed` to `SprintSpeed`; from `Completed`, set it back to `WalkSpeed`.

The design decision is a separate context rather than another mapping in `IMC_Default`. Sprint is not available in every situation (not in a vehicle, not while carrying a heavy object), and a separate layer can be removed with one `Remove Mapping Context` call without editing the default controls. The rejected alternative, a `bCanSprint` check inside the sprint event, works but spreads the rule across every place that changes it.

`Started` and `Completed` are used rather than `Triggered`, because the speed only needs setting when the state changes, not every frame the key is held.

### 5.2 Measure It

In the demo build, holding `W` alone for half a second moved the character 224 cm; holding `W` and `Left Shift` moved it 300 cm, with `Max Walk Speed` reading 1000 while Shift was held and 600 after release. The distances are less than speed times time because the character accelerates from rest.

### 5.3 Draw the Trace

In `BP_DemoCharacter`, set `Draw Debug Type` on `Line Trace By Channel` to `For Duration` and `Draw Time` to `2.0`. Play, look at the door and press `E`: a line appears from the camera to the door, red up to the hit and green past it. Open the door, look through the doorway and press `E` again: the line is red all the way, because nothing blocks it, so the cast never runs. This is the Lab 2 Step 12 fault, seen rather than inferred.

---

## 6. Common Pitfalls

| Symptom | Cause | Fix |
|:--------|:------|:----|
| No key does anything | The mapping context was never added, or was added before the pawn had a controller | Add it after `Cast To PlayerController` succeeds at `Event BeginPlay` |
| An event never fires though its key is mapped | The event node uses a same-named action from another folder | Check `Input Action` in the event node's `Details` |
| The level still spawns the template character | No `GameMode Override`, or the override's `Default Pawn Class` is not set | Set both, then compile the game mode |
| Score or inventory resets on death or level change | Stored on the pawn or controller | Move it to Player State (death) or Game Instance (level change) |
| Interact hits the player's own capsule | `Ignore Self` turned off, or the trace starts inside another component | Keep `Ignore Self` on; start at the camera |
| A trace never hits a mesh you can see | The mesh ignores the trace channel | Set the mesh's response to the channel to `Block` |
| Two actions fire from one key | Legacy and Enhanced Input both bound to it | Remove the Legacy mapping when converting |
| Sprint does nothing | `IMC_Sprint` added at a lower priority than a context that maps Shift to something else | Raise its priority or remove the conflicting mapping |

---

## 7. Exercises

1. Lifetime table. For your group game, list ten pieces of state (for example health, ammo, unlocked levels, current objective). Acceptance: each is assigned to a framework class with a one-line lifetime justification, and at least one is moved from where your team currently keeps it.
2. Respawn. Make the player's pawn respawn at the `Player Start` when it falls below a height, keeping the same controller. Acceptance: after respawn, the controls still work without re-adding the mapping context, and you can explain why.
3. Hold to interact. Change `IA_Interact` so the door toggles only after `E` is held for 0.5 seconds. Acceptance: a tap does nothing, a hold toggles once, and you used a trigger, not a timer in the graph.
4. Context layer. Create `IMC_Inspect` that remaps `W` and `S` to zoom the camera in and out while a key is held. Acceptance: while held, walking forward stops and zoom works; on release, walking returns. No change to `IMC_Default`.
5. Stretch: trace cost. Place 200 actors in front of the player and trace every frame with `Line Trace By Channel`, then with `Multi Line Trace By Channel`. Acceptance: compare `stat game` for each and state when a multi trace is worth its cost.

---

## 8. Reflective Questions

1. A teammate keeps the player's ammo count in the Game Mode "so everything can reach it". Using the lifetime and ownership columns in Section 4.1, argue for where it should live, including what breaks first if it stays.
2. Sprint was a second mapping context rather than a check inside the event. Describe a feature in your group game where a context layer would remove code, and one where it would add complexity for no gain.
3. The interaction trace uses `Visibility`. Give an example from a commercial game where interaction must pass through something visible (glass, a fence, foliage), and say how a dedicated channel would solve it.
4. The cast to `BP_Door` works today. What evidence from your own project (number of interactable types, who builds them) would tell you it is time to replace it?

---

## 9. How This Builds

Week 3 removes the cast to `BP_Door`. The door implements `BPI_Interactable`, and the trace calls `Interact` on whatever it hits, so `BP_PlayerCharacter` no longer depends on any interactable class. Switches then tell the door to open through an Event Dispatcher, the Observer pattern. The input set-up, game mode override and camera trace from this week carry forward unchanged; Week 5 returns to the Game State and Game Instance from Section 4.1 for game phase and service access.

---

## Glossary

| Term | Definition |
|:-----|:-----------|
| Character | A pawn with a capsule, skeletal mesh and walking, jumping and falling movement |
| Collision channel | A category that each component responds to with Ignore, Overlap or Block |
| Collision preset | A named set of collision responses applied to a component |
| Enhanced Input | The Unreal Engine 5 input system built from Input Actions and Input Mapping Contexts |
| Enhanced Input event | A Blueprint event for one Input Action, with Started, Triggered, Ongoing, Canceled and Completed outputs |
| Game Instance | The object that exists for the whole run of the game and survives level changes |
| Game Mode | The class that sets a level's rules and decides which classes to spawn |
| Game State | Level-long state shared with every player |
| Gameplay framework | The set of classes the engine creates and connects when a level starts |
| Hit | A blocking collision reported between two components |
| Hit Result | The data returned by a trace or hit: actor, component, location, normal, distance |
| HUD | A per-controller canvas for drawing over the view, mostly replaced by UMG widgets |
| Input Action | An asset that names something the player wants to do and its value type |
| Input Mapping Context | An asset that binds keys to Input Actions, with modifiers and triggers |
| Legacy Input | The older input system of named Action and Axis Mappings in Project Settings |
| Line trace | A test of a straight line against the physics scene that reports the first blocking hit |
| Mapping context | Short for Input Mapping Context |
| Modifier | A per-key step that changes an input value before the action receives it |
| Object type | The collision category a component is, such as WorldStatic or Pawn |
| Pawn | An actor that can be possessed and moved by a controller |
| Player Controller | The class that represents a player's will: input, camera and HUD |
| Player State | Per-player data that other players can see |
| Possession | The link between one controller and the pawn it drives |
| Priority | The value that decides which mapping context wins when two map the same key |
| Response | How a component reacts to a collision channel: Ignore, Overlap or Block |
| Separation of concerns | Giving each class one responsibility that matches its role and lifetime |
| Trace channel | A collision channel used only by traces, such as Visibility |
| Trigger | A per-mapping rule that decides whether an action fires, such as Hold or Tap |
