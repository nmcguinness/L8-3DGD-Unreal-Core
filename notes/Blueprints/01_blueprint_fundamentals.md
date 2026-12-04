---
title: "01 - Blueprint Fundamentals"
doc-type: "note"
module-code: "COMP I8015"
module-title: "3D Game Development"
programme: "BSc (Hons) in Computing in Games Development"
stage: 4
institution: "Dundalk Institute of Technology (DkIT)"
author: "Niall McGuinness"
prerequisites: []
feeds_into: []
last-updated: "2026-11-26"
---

# 01 - Blueprint Fundamentals

Lab: [Lab 1 - Interactive Door](../../labs/Blueprints/lab_1_interactive_door.md)

## Key Concepts

1. **An Actor is a container** - its behaviour comes from the components it holds and the graph that drives them.
2. **Classes, not levels, own behaviour** - logic in a Blueprint class travels with every instance; logic in the Level Blueprint is stuck in one map.
3. **Expose values, hide wiring** - designers change Instance Editable variables; they never need to open the graph.
4. **Events start everything** - nothing in a graph runs until an event fires, and each event has a defined moment in the actor's life.
5. **White wires are order, coloured wires are data** - execution pins decide when, data pins decide with what.
6. **Pure nodes run every time they are read** - a pure node has no execution pin and is evaluated again for each node that pulls its value.
7. **Pick the smallest tool that works** - a function for reusable logic with a result, a custom event for something that happens, a macro only for flow shapes.
8. **The Construction Script runs in the editor** - use it to build the actor from its settings, not for gameplay.
9. **Do not Tick what can wait** - a Timeline or an event costs nothing while idle; Tick costs every frame for every instance.
10. **Debug with evidence** - a breakpoint and a watched value replace guessing with an observed fact.

---

## 1. Framing Question

What actually runs when I press Play, and in what order?

Vevox poll: "When you press Play, which of these do you think runs first: BeginPlay, Tick, or the Construction Script?"

---

## 2. What You Will Learn

| Skill | You can... |
|:------|:-----------|
| Read the editor | Find a Blueprint's components, variables, graph and compiler results without searching |
| Model an Actor | Explain which component should be the parent of which, and why |
| Choose where logic lives | Justify putting behaviour in a Blueprint class rather than the Level Blueprint |
| Expose tuning values | Make a value Instance Editable and change it on one placed actor only |
| Trace execution | Predict the order in which events and nodes run for a given graph |
| Choose a graph tool | Pick between a function, a custom event and a macro for a given job |
| Animate without Tick | Drive a motion with a Timeline and explain what that saves |
| Debug a graph | Use a breakpoint and a watched value to locate a fault |

---

## 3. Why This Matters

Your group game is being built by several people in Blueprints. Most Blueprint problems that reach a playtest are not missing features but structural ones: logic stuck in a Level Blueprint that cannot be reused, values hard-coded into graphs that designers cannot tune, and dozens of actors each running Event Tick to do nothing. These cost time in every later week, because each new feature has to work around them.

This session sets the foundations the rest of the course builds on: an actor that owns its own behaviour, exposes only the values a designer should change, and does work only when something happens.

---

## 4. Core Ideas

### 4.1 The Editor at a Glance

A **Blueprint** is an asset that defines a class visually. Its editor has a small number of panels you will use every session:

| Panel | What it holds |
|:------|:--------------|
| `Components` | The actor's parts, as a tree. The indent shows which component is attached to which |
| `My Blueprint` | Graphs, functions, macros, variables and event dispatchers defined in this class |
| `Details` | Settings for whatever is selected: a component, a variable or a node |
| `Viewport` | A preview of the actor's components |
| `Event Graph` | Where events are wired to actions |
| `Compiler Results` | Errors and warnings after you press `Compile` |

<!-- IMAGE: search "UE5 Blueprint editor layout Components My Blueprint Details Event Graph" -->

`Compile` turns the graph into the class the game runs. Until you compile, your changes are not in the game, and some fields (such as a new variable's `Default Value`) do not appear.

### 4.2 Actors and Components

An **Actor** is anything that can be placed in or spawned into a level. On its own it has no shape, no collision and no position. A **Component** adds one capability: a mesh to draw, a box to detect overlaps, a point in space to rotate around.

Scene Components have a transform and form a tree. A child moves, rotates and scales with its parent, so the tree is a design decision, not a filing system.

```mermaid
flowchart TD
    accTitle: Component tree of the Lab 1 door
    accDescr: DefaultSceneRoot is the root. Trigger and Hinge are both children of the root. DoorMesh is a child of Hinge, so rotating Hinge swings the mesh while Trigger stays still.
    R[DefaultSceneRoot] --> T[Trigger - Box Collision]
    R --> H[Hinge - Scene]
    H --> M[DoorMesh - Static Mesh]
```

The engine cube turns around its centre. Placing it under a `Hinge` at the door's edge lets you rotate the hinge and have the mesh swing like a door. The `Trigger` is a sibling of `Hinge`, not a child, so it stays still while the door moves.

The principle is **composition**: you build behaviour by combining small components rather than by writing one large class. Week 4 returns to this with Actor Components you author yourself.

### 4.3 Blueprint Classes and the Level Blueprint

A **Blueprint class** defines a type. Every instance you place shares its components and graph. The **Level Blueprint** belongs to one map and can reference actors placed in that map.

| | Blueprint class | Level Blueprint |
|:--|:----------------|:----------------|
| Reuse | Every instance, in every level | One map only |
| Who can find the logic | Anyone who opens the class | Only someone who knows to open that map's Level Blueprint |
| Merge conflicts | One asset per class | One asset per level, shared by everyone editing the level |
| Typical legitimate use | Almost everything | One-off level events, such as a cinematic trigger, that will never be reused |

The decision: put behaviour in the class of the thing that behaves. A door that opens itself is a `BP_Door`, not a Level Blueprint graph that opens "Door_3". The Level Blueprint is not wrong, but every line in it is logic that cannot travel to the next level, and in a team it becomes a file several people want to edit at once.

### 4.4 Variables and Instance Editable

A **variable** stores a value on each instance. Its type (`Boolean`, `Integer`, `Float`, `Vector`, `Rotator`, an object reference and so on) fixes what it can hold and what pins it connects to.

Two flags matter from the first session:

| Flag | Effect |
|:-----|:-------|
| **Instance Editable** | The value can be changed on each placed actor in `Details`. The eye icon in `My Blueprint` is open |
| **Expose on Spawn** | The value appears as an input pin on `Spawn Actor from Class`, so code that spawns the actor sets it at creation |

This is **encapsulation** in Blueprint form. The door exposes `OpenAngle` and `OpenSpeed` because those are the decisions a designer owns. It does not expose the Timeline or the hinge, because nobody outside the door should change how it moves. A changed instance value shows a reset arrow in `Details`, which is the first place to look when one copy of an actor behaves differently from the rest.

Give exposed variables a `Category` and a `Tooltip`. A designer reading `OpenSpeed: 1` needs to know whether larger is faster or slower.

### 4.5 Events and Execution Order

An **event** is an entry point: a red node with an execution output and no execution input. Nothing in a graph runs unless an event starts it.

| Event | Fires |
|:------|:------|
| Construction Script | In the editor, each time the actor is placed, moved or has a value changed; and once when it spawns at runtime |
| `Event BeginPlay` | Once, when play starts or the actor spawns into a playing world |
| `On Component Begin Overlap` | When another component starts overlapping the bound component |
| `On Component End Overlap` | When that overlap stops |
| `Event Tick` | Every frame, for every instance with ticking enabled |

```mermaid
sequenceDiagram
    accTitle: Order of events for an actor from placement to play
    accDescr: In the editor the Construction Script runs when the actor is placed or changed. When Play is pressed the Construction Script runs once more as the actor is created, then BeginPlay runs once, then Tick runs every frame, with overlap events arriving whenever a collision begins or ends.
    participant E as Editor
    participant A as Actor
    E->>A: Construction Script on place or change
    E->>A: Press Play - Construction Script
    A->>A: BeginPlay once
    loop Every frame
        A->>A: Tick
    end
    A->>A: Overlap events when they happen
```

A new Actor Blueprint shows `Event BeginPlay`, `Event ActorBeginOverlap` and `Event Tick` greyed out. They are placeholders and do nothing until something is connected to them.

The overlap events in the lab are **component bound events**: they belong to one component (`Trigger`), not to the whole actor. They report the `Other Actor`, which is what lets the door check who arrived.

### 4.6 Execution Pins, Data Pins, Pure and Impure Nodes

An **execution pin** (white, arrow-shaped) sets order: the node runs when execution reaches it. A **data pin** (coloured by type) carries a value into or out of a node.

An **impure node** has execution pins. It runs once when execution reaches it, and it usually changes something (`Set Relative Rotation`, `Play`). A **pure node** has no execution pins. It runs when a later node needs its value, and again for every node that needs it (`Get Player Pawn`, `Lerp`, `Make Rotator`).

```mermaid
flowchart LR
    accTitle: Execution and data flow in the door's update chain
    accDescr: The Timeline Update execution pin runs Set Relative Rotation. To get its New Rotation value, Set Relative Rotation pulls from Make Rotator, which pulls from Lerp, which pulls from the Timeline Alpha and the OpenAngle variable.
    U[DoorTimeline Update] -->|execution| S[Set Relative Rotation on<br>Hinge]
    A[DoorTimeline Alpha] -->|data| L[Lerp 0 to OpenAngle]
    O[OpenAngle] -->|data| L
    L -->|data| R[Make Rotator Yaw]
    R -->|data| S
```

Read a graph by following the white wires to see what happens and in what order. Then, at each impure node, follow its data pins backwards to see where each value comes from. Because pure nodes re-run for each reader, a costly pure node wired to five inputs runs five times. If a value is expensive or must not change between reads, store it in a variable first.

### 4.7 Functions, Macros and Custom Events

| Tool | Use it for | Key property |
|:-----|:-----------|:-------------|
| **Function** | Reusable logic, often with inputs and a return value | Runs immediately, cannot contain latent nodes such as `Delay` or a Timeline; can be marked pure |
| **Custom Event** | Something that happens, which other graphs or timers can trigger | Lives in the Event Graph, can contain latent nodes, has no return value |
| **Macro** | Reusable flow shapes with several execution outputs | Copied into each place it is used; local to its Blueprint or a macro library |

The default is a function: it has a name, a clear interface and can be called from other Blueprints. Use a custom event when the work needs time (a Timeline, a `Delay`) or is a response to something. Use a macro rarely, for flow shapes such as a gate with several exits; because a macro is copied, a fault in it is copied too.

### 4.8 The Construction Script

The **Construction Script** is a graph that runs whenever the actor is built: in the editor each time it is placed or edited, and at runtime when it spawns. Use it to set the actor up from its own variables, for example sizing a trigger box from an exposed width. A designer then sees the result in the level without pressing Play.

Do not put gameplay in it. It runs before `BeginPlay`, it runs many times while someone drags the actor around, and the editor version of it has no player, no game mode and no other actors' `BeginPlay` results.

### 4.9 Timelines and the Cost of Tick

The **Update Method** is the pattern of giving every object a chance to do a small amount of work each frame. `Event Tick` is Unreal's version: it fires every frame for every ticking instance. It is the right tool when something genuinely changes every frame, such as a camera following a target.

Its cost is that it runs whether or not there is anything to do. Fifty closed doors on Tick do fifty checks a frame to find out that nothing has changed.

A **Timeline** is a component with one or more curves. When you call `Play`, it fires `Update` each frame until it reaches the end, then `Finished`, and then it stops. `Reverse` runs the curve backwards from its current position. While it is not playing it costs nothing.

```mermaid
stateDiagram-v2
    accTitle: Timeline states driven by the door's trigger
    accDescr: The Timeline starts idle at position 0. Play moves it to playing forward, which fires Update each frame until it reaches the end and becomes idle at position 1. Reverse moves it to playing backward until it is idle at 0 again. Play or Reverse can interrupt the other part way through.
    [*] --> Closed
    Closed --> Opening: Play
    Opening --> Open: reaches end
    Opening --> Closing: Reverse
    Open --> Closing: Reverse
    Closing --> Closed: reaches start
    Closing --> Opening: Play
```

The door's track `Alpha` rises from 0 to 1 over one second. A `Lerp` turns that into an angle between 0 and `OpenAngle`. `Set Play Rate` scales the whole curve, so `OpenSpeed` 2 opens the door in half a second without editing the curve.

The rule is not "never Tick". It is: if the work happens in response to something, start it from that event and stop it when it is done.

### 4.10 Debugging: Print String, Breakpoints and Watches

| Tool | What it tells you | Cost |
|:-----|:------------------|:-----|
| **Print String** | That execution reached this point, and any value you feed it | You add and remove nodes; easy to leave behind |
| **Breakpoint** | Execution paused here; every pin's current value is visible on hover | Nothing to clean up in the graph except the breakpoint itself |
| **Watch** | A chosen pin's value kept on screen while paused | None |

A breakpoint is the faster route when the question is "why does this value not look right?", because you see every value at the paused node at once. `Print String` is useful when you need a record over time, such as how many overlaps fired.

Work from a hypothesis. Before you press Play, decide which node you expect to show a wrong value. If it does not, your hypothesis was wrong and the fault is earlier in the chain. Breaking at the last node that should change something (`Set Relative Rotation` for a door) splits the problem in half: either it is never reached, or it is reached with the wrong value.

---

## 5. Worked Example

The demo builds a pickup that spins, then breaks it in a way that the graph cannot show, and finds the fault with a breakpoint. The finished assets are `BP_RotatingPickup` and `Lvl_Notes01` in `Content/GD/Notes01/Demo/`.

### 5.1 Build the Pickup

1. Create an Actor Blueprint named `BP_RotatingPickup`. Add a `Static Mesh` component named `PickupMesh`, set to the engine `Cube`, `Location` Z `50`, `Scale` `0.5` on each axis.
2. Add a `Float` variable `RotationSpeed`: `Instance Editable`, `Category` `Pickup`, `Tooltip` `Spin speed in degrees per second.` Compile and set the default to `90`.
3. Wire the graph:

```mermaid
flowchart LR
    accTitle: BP_RotatingPickup Event Graph
    accDescr: Event Tick runs Add Actor Local Rotation. Its Delta Rotation comes from Make Rotator, whose Yaw is RotationSpeed multiplied by the Tick Delta Seconds.
    T[Event Tick] -->|execution| A[Add Actor Local Rotation]
    S[RotationSpeed] --> X[Multiply]
    D[Tick Delta Seconds] --> X
    X --> R[Make Rotator Yaw]
    R -->|Delta Rotation| A
```

Multiplying by `Delta Seconds` turns "degrees per second" into "degrees this frame". Without it the pickup would spin 90 degrees per frame: unreadably fast, and faster on a faster machine.

The design decision is Tick, and that is deliberate here: a spinning pickup changes every frame for as long as it exists, which is the case Tick is for. The production alternative is a `Rotating Movement` component, which does the same job without a graph. It is rejected for the demo only because the point is to see the Update Method working; in your game, prefer the component. A Timeline is rejected because there is no start or end.

### 5.2 Break It

Place two pickups in `Lvl_Notes01`. Select the second (`Pickup_Broken`) and set its `RotationSpeed` to `0` in `Details`. Press Play: one spins, one does not. The graph is identical for both, so reading the graph will not find the fault.

### 5.3 Find It

1. Hypothesis: "`Event Tick` is not firing for the broken one."
2. Select `Add Actor Local Rotation` and press `F9` to set a breakpoint. Press Play. Execution pauses. In the Blueprint editor's debug object selector, choose `Pickup_Broken`.
3. Evidence: the breakpoint is reached for both, so the hypothesis is wrong. Tick fires.
4. Hover the `Multiply` result. It is `0` for `Pickup_Broken` and about `1.5` for the working one (90 degrees per second at 60 frames per second).
5. Hover `RotationSpeed`: `0`. The class default is `90`, so the instance has been overridden. In the level, the `Details` panel for `Pickup_Broken` shows `RotationSpeed` with a reset arrow.

The lesson: when one instance misbehaves and the others do not, the graph is almost never the cause. Check the instance's values first.

---

## 6. Common Pitfalls

| Symptom | Cause | Fix |
|:--------|:------|:----|
| A new variable has no `Default Value` field | The Blueprint has not been compiled since the variable was added | Compile, then set the default |
| One placed actor behaves differently from the rest | An Instance Editable value is overridden on that instance | Look for the reset arrow in `Details`; reset or correct it |
| An overlap event fires at the start of play with nobody near | The trigger overlaps another component of the same actor | Check `Other Actor` before acting on the overlap |
| A mesh rotates around its centre instead of its edge | The mesh is rotated directly, and its pivot is at its centre | Rotate a parent Scene Component placed at the pivot point |
| A Timeline plays but nothing moves | The float track is flat: both keys have the same value | Open the Timeline editor and check the last key's `Value` |
| Logic works in one level and is missing in another | It was built in the Level Blueprint | Move it into the class of the actor that behaves |
| Motion speed depends on frame rate | A per-frame value is not multiplied by `Delta Seconds` | Multiply the per-second rate by `Delta Seconds` |
| Changes do not appear in the game | The Blueprint was not compiled | Compile; check `Compiler Results` for errors |

---

## 7. Exercises

1. Read the order. Without pressing Play, write down the order in which nodes run in your Lab 1 door from the moment the player enters the trigger to the moment the door is fully open. Acceptance: then confirm it with breakpoints on three of the nodes, and note any step you got wrong.
2. Construction Script sizing. Add an Instance Editable `Float` `DoorWidth` to `BP_Door` and use the Construction Script to set `DoorMesh` scale Y, `DoorMesh` location Y and the `Trigger` extent from it. Acceptance: changing `DoorWidth` on a placed door resizes it in the editor without pressing Play, and the door still swings from its edge.
3. Function or event. Move the hinge rotation into a function `SetOpenAmount(Alpha)`. Then try moving the `Play` call into a function as well. Acceptance: explain in two sentences why the first works and what the editor tells you about the second.
4. Pure node cost. Wire one `Get Player Pawn` into two `Equal (Object)` nodes and add a `Print String` after each. Acceptance: explain, with reference to Section 4.6, whether `Get Player Pawn` runs once or twice, and how you would confirm it.
5. Stretch: measure Tick. Place 100 `BP_RotatingPickup` actors, then 100 of a copy that uses a `Rotating Movement` component instead. Compare `stat game` for each. Acceptance: a short note with the numbers and a recommendation for your group game.

---

## 8. Reflective Questions

1. Your group has a Level Blueprint that opens every door in level 2. Argue for or against moving that logic into `BP_Door`, using evidence from how your team works (who edits which files, how often levels change).
2. `OpenAngle` is Instance Editable but the Timeline is not. Where would you draw that line for an enemy Blueprint in your game, and what would you expose?
3. A teammate says Tick is "fine because the game runs at 60 fps on my machine". What measurement would you take to test that claim, and on which machine?
4. In the worked example the first hypothesis was wrong. What did the breakpoint tell you that a `Print String` on Tick would not have?

---

## 9. How This Builds

Week 2 moves the player from the template character to `BP_PlayerCharacter` with Enhanced Input, and replaces "walk into the trigger" with "look at the door and press Interact". The door will be found with a line trace and opened by casting to `BP_Door`, which reuses this week's Timeline unchanged. That cast is the flaw Week 3 removes with a Blueprint Interface. The Instance Editable values and event-driven motion from this week are assumed from now on: every later lab exposes its tuning values and avoids Tick unless the work happens every frame.

---

## Glossary

| Term | Definition |
|:-----|:-----------|
| Actor | Anything that can be placed in or spawned into a level |
| Blueprint | An asset that defines a class with visual graphs |
| Blueprint class | A Blueprint that defines a reusable type; every instance shares its components and graph |
| Breakpoint | A marker on a node that pauses execution when the node is reached |
| Component | A part of an actor that adds one capability, such as a mesh, a collision shape or a transform |
| Component bound event | An event that belongs to one component, such as `On Component Begin Overlap (Trigger)` |
| Composition | Building behaviour by combining small components rather than one large class |
| Construction Script | A graph that runs whenever the actor is built, in the editor and at spawn |
| Custom Event | A named event you define, which can be triggered by other graphs or timers |
| Data pin | A coloured pin that carries a value into or out of a node |
| Encapsulation | Exposing only the values others should change and keeping the workings internal |
| Event | An entry point node that starts execution |
| Execution pin | A white pin that sets the order in which nodes run |
| Expose on Spawn | A variable flag that adds the variable as an input on `Spawn Actor from Class` |
| Function | Reusable graph logic with inputs and outputs that runs immediately |
| Impure node | A node with execution pins that runs once when execution reaches it |
| Instance Editable | A variable flag that lets each placed actor have its own value |
| Level Blueprint | A graph that belongs to one level and can reference actors placed in it |
| Macro | A reusable graph fragment that is copied into each place it is used |
| Print String | A node that writes a message to the screen and the Output Log when execution reaches it |
| Pure node | A node with no execution pins, evaluated each time a later node needs its value |
| Timeline | A component that plays curves over time and fires `Update` only while playing |
| Update Method | The pattern of giving each object a chance to do work every frame |
| Variable | A named value stored on each instance of a class |
| Watch | A pin value kept visible while execution is paused |
