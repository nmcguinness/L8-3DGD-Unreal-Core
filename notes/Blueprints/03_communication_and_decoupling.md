---
title: "03 - Communication and Decoupling"
doc-type: "note"
module-code: "COMP I8015"
module-title: "3D Game Development"
programme: "BSc (Hons) in Computing in Games Development"
stage: 4
institution: "Dundalk Institute of Technology (DkIT)"
author: "Niall McGuinness"
prerequisites: ["02_gameplay_framework_and_input.md"]
feeds_into: []
last-updated: "2026-11-27"
---

# 03 - Communication and Decoupling

Lab: [Lab 3 - Interface and Dispatcher Puzzle](../../labs/Blueprints/lab_3_interface_and_dispatcher_puzzle.md)

## Key Concepts

1. **Every reference is a dependency** - if Blueprint A names Blueprint B, A cannot load or compile without B.
2. **A cast is a question with a class in it** - "are you a door?" ties the asker to the door class.
3. **Ask for a capability, not a class** - an interface call asks "can you do this?" and works on any class that says yes.
4. **An interface message to a non-implementer is silent** - nothing happens and nothing is reported.
5. **The sender should not know its listeners** - a dispatcher announces a change; whoever bound to it reacts.
6. **Bind once, at a known moment** - subscribe at `Event BeginPlay` (or when the listener first needs it), not every time something happens.
7. **The listener knows the sender, not the other way round** - Observer moves the dependency to the side that cares.
8. **Decide from state, not from one event** - when several inputs matter, ask all of them rather than trusting the latest message.
9. **Measure dependencies, do not guess** - the Reference Viewer and Size Map show what a Blueprint drags in.
10. **Choose the weakest link that does the job** - between gameplay actors, prefer a direct reference, an interface or a dispatcher to a cast.

---

## 1. Framing Question

How do two Blueprints talk without knowing about each other?

Vevox poll: "Your player can use doors, chests, levers and lifts. How many casts should the player's Interact code contain?"

---

## 2. What You Will Learn

| Skill | You can... |
|:------|:-----------|
| Read dependencies | Use the Reference Viewer and Size Map to show what a Blueprint depends on |
| Explain a cast's cost | State what a `Cast To` node adds to the caller's dependencies and loading |
| Use an interface | Define, implement and call a Blueprint Interface, and predict what happens on a non-implementer |
| Use a dispatcher | Declare, call and bind an Event Dispatcher so a sender has no knowledge of its listeners |
| Manage binding lifetime | Say when to bind and unbind, and what happens when a sender or listener is destroyed |
| Choose a mechanism | Pick direct reference, interface, dispatcher or cast for a given pair of actors and justify it |

---

## 3. Why This Matters

In Week 2 the player opened the door by casting to `BP_Door`. It works for one door class. A group game has dozens of things the player can use, built by different people over months. If each one needs another cast in the player, the player Blueprint becomes the file everyone has to edit, it loads every interactable class and their meshes whenever it loads, and one renamed class breaks the player.

Communication mechanisms decide which Blueprints depend on which. Choosing them well is what lets a teammate add a new interactable or a new puzzle element without touching anyone else's asset.

---

## 4. Core Ideas

### 4.1 Four Ways Actors Talk

| Mechanism | The caller knows | The receiver knows | Typical use |
|:----------|:-----------------|:-------------------|:------------|
| **Direct reference** | The exact actor (a variable set in the level) | Nothing | A door wired to a specific switch by a designer |
| **Cast** | The receiver's class | Nothing | Getting class-specific data from something you already know the type of |
| **Blueprint Interface** | Only the interface | That it implements the interface | Many unrelated classes answering the same request (Interact) |
| **Event Dispatcher** | Nothing (it announces) | The sender, to bind | Many listeners reacting to one change (a switch flipped) |

The first two point from caller to a concrete thing. The last two exist to break that link: an interface removes the class from the call, and a dispatcher reverses who needs to know whom.

### 4.2 Direct References

A **direct reference** is a variable holding a specific actor. Make it `Instance Editable` and a designer picks the actor on the placed instance in `Details`, with the drop-down or the eyedropper. Lab 3's `Switches` array is a list of direct references.

It is the simplest and cheapest link: no searching, no class test. Its cost is that the variable's type is a class, so the owner depends on that class, and a designer must wire every instance. Avoid replacing it with `Get All Actors of Class` at runtime: that searches every actor in the level each time it runs and silently picks up actors you did not mean.

### 4.3 Casting and Hard References

A **cast** tests whether an object is of a given class and, if so, gives you a reference typed as that class. The test is cheap at runtime. The cost is in the asset, not the frame: a `Cast To BP_Door` node makes the caller a **hard reference** to `BP_Door`. When the caller loads, `BP_Door` loads, and so does everything `BP_Door` references.

```mermaid
flowchart LR
    accTitle: Hard references pulled in by the Week 2 player character
    accDescr: The Week 2 BP_PlayerCharacter references the four input assets and, through its Cast To BP_Door node, BP_Door. BP_Door in turn references the engine Cube mesh. All of these load whenever the player character loads.
    P[W2 BP_PlayerCharacter] --> I[IA_Move, IA_Look,<br>IA_Interact, IMC_Default]
    P -->|Cast To BP_Door| D[W2 BP_Door]
    D --> C[Engine Cube mesh]
```

Two editor tools show this. The **Reference Viewer** (right-click an asset, `Reference Viewer`) draws what an asset depends on and what depends on it. The **Size Map** (right-click, `Size Map`) shows the memory and disk size of an asset together with everything it pulls in.

Casts are not banned. Casting to an engine class such as `PlayerController` (Lab 2's mapping context set-up) costs nothing extra, because that class is always loaded. Casting to a Blueprint you already depend on adds nothing new. The problem is a gameplay actor casting to other gameplay actors' Blueprints, because those links multiply.

### 4.4 Blueprint Interfaces

A **Blueprint Interface** is an asset that lists function signatures with no bodies. A class **implements** it in `Class Settings > Interfaces`, and then provides each function.

| Interface function | Implemented as | Example |
|:-------------------|:---------------|:--------|
| No outputs | An event in the Event Graph | `Interact (Interactor)` |
| One or more outputs | A function | `GetPrompt` returning `Prompt` |

A caller sends an **interface message** to any object: `Interact (Message)` with `Target` set to the hit actor. If the target implements the interface, its implementation runs. If it does not, nothing happens: no error, no log line. In Lab 3, pressing Interact on the door does exactly that, because the door does not implement `BPI_Interactable`.

```mermaid
sequenceDiagram
    accTitle: An Interact message sent to two different actors
    accDescr: The player's trace hits a switch and sends the Interact message; the switch implements BPI_Interactable, so its Interact event runs and it toggles. The trace then hits the door and sends the same message; the door does not implement the interface, so nothing happens.
    participant P as BP_PlayerCharacter
    participant S as BP_Switch
    participant D as BP_Door
    P->>S: Interact message
    S->>S: Event Interact runs, bIsOn flips
    P->>D: Interact message
    Note over D: Not implemented, nothing happens
```

The player now depends only on `BPI_Interactable`. Any teammate can add a new interactable by implementing it, without opening the player. This is the **Interface** pattern: depend on what something can do, not on what it is.

Silence is a trade-off. It is what you want for "use whatever I am looking at", where most things are not usable. It hides mistakes when you expected the target to respond; use `Does Implement Interface` first when a missing implementation should be reported.

### 4.5 Event Dispatchers and the Observer Pattern

An **Event Dispatcher** is a list of events to run when the owner says so. The owner declares it (with any inputs), and calls it when something happens. Other Blueprints **bind** one of their own events to it.

| Step | Who | Node |
|:-----|:----|:-----|
| Declare | Sender | `My Blueprint > Event Dispatchers > +`, with inputs such as `bNowOn` |
| Call | Sender | `Call OnSwitchToggled` after the change |
| Bind | Listener | `Bind Event to On Switch Toggled`, with a custom event whose inputs match |
| Unbind | Listener | `Unbind Event from On Switch Toggled` when it should stop listening |

```mermaid
flowchart LR
    accTitle: Observer wiring in the Lab 3 puzzle
    accDescr: At BeginPlay the door loops over its Switches array and binds HandleSwitchToggled to each switch's OnSwitchToggled dispatcher. When either switch is used it calls OnSwitchToggled, which runs HandleSwitchToggled on the door. The door then asks AreAllSwitchesOn and plays or reverses its Timeline.
    D[BP_Door BeginPlay] -->|binds to each| A[Switch_A OnSwitchToggled]
    D -->|binds to each| B[Switch_B OnSwitchToggled]
    A -->|calls| H[Door HandleSwitchToggled]
    B -->|calls| H
    H --> Q[AreAllSwitchesOn]
    Q --> T[Play or Reverse<br>DoorTimeline]
```

This is the **Observer** pattern. The switch (the subject) knows nothing about doors; it only announces. The door (the observer) knows about switches, because it chose to listen. Add a light that turns on with the switch, and only the light changes.

The door ignores the dispatcher's `bNowOn` value and calls `AreAllSwitchesOn` instead. One switch turning on does not tell the door whether all of them are on; reading the state of every switch does. Decisions that depend on several inputs should be made from current state, with the event used only as the prompt to check.

### 4.6 Binding Lifetime

A binding lasts until it is removed or one side is destroyed. That raises three rules.

1. Bind once. Bind at `Event BeginPlay`, or at the moment the listener starts caring (for example when the player picks up an item). Binding inside an event that fires repeatedly is a common source of handlers that run more often than expected.
2. Bind after both sides exist. The door's `Switches` are placed in the level, so they exist by `Event BeginPlay`. Actors spawned later must be bound when they are spawned.
3. Unbind when the relationship ends. A listener that should stop reacting while it still exists (a door that is permanently unlocked, a UI that is hidden) must call `Unbind Event` or `Unbind All Events`. When either side is destroyed, the engine stops calling the binding, but logic that depended on it (counts, cached state) does not update itself; Lab 3 Extension 2 asks you to observe this.

### 4.7 Choosing the Mechanism

| Situation | Use | Why |
|:----------|:----|:----|
| A designer links this actor to that specific actor | Direct reference, Instance Editable | Cheapest; the link is visible on the instance |
| The caller handles many unrelated classes the same way | Interface | The caller depends only on the interface |
| Many listeners react to one sender's change | Dispatcher | The sender depends on no listener |
| You need class-specific data and already depend on that class, or it is an engine class | Cast | No new dependency is added |
| A gameplay actor needs to call another gameplay actor's class directly | Reconsider: interface or dispatcher | A cast here is the dependency that multiplies |

Lab 3 uses three of them: direct references (the door's `Switches`), an interface (the player's Interact), and a dispatcher (the switches' `OnSwitchToggled`). The remaining dependency, the door naming `BP_Switch` as the type of `Switches`, is deliberate: the door genuinely is built from switches, and it points from listener to subject, which is the direction Observer intends.

---

## 5. Worked Example

The demo measures the Week 2 cast and then shows it gone. Both characters are already in the project: `Content/GD/Notes02/Lab02/Blueprints/BP_PlayerCharacter` (with the cast) and `Content/GD/Notes03/Lab03/Blueprints/BP_PlayerCharacter` (with the interface message).

### 5.1 Before: the Week 2 Character

1. Right-click `Content/GD/Notes02/Lab02/Blueprints/BP_PlayerCharacter` and open `Reference Viewer`. It shows the four input assets and `BP_Door`.
2. Right-click it again and open `Size Map`. Read the total size, then find `BP_Door` and the engine `Cube` inside it.

The asset registry for the course project lists these hard dependencies of the Week 2 character, including those reached through other assets:

| Dependency | Reached through |
|:-----------|:----------------|
| `GD/Shared/Input/IA_Interact`, `IA_Look`, `IA_Move`, `IMC_Default` | The input events and `Add Mapping Context` |
| `GD/Notes02/Lab02/Blueprints/BP_Door` | `Cast To BP_Door` |
| `/Engine/BasicShapes/Cube` | `BP_Door`'s `DoorMesh` |

### 5.2 The Refactor

1. In the Week 3 character's `IA_Interact` chain, `Cast To BP_Door` and `Toggle Door` are replaced by `Interact (Message)` from `BPI_Interactable`, with `Target` from `Hit Actor` and `Interactor` from `self`.
2. The door no longer has `ToggleDoor`. Switches implement `BPI_Interactable`; the door listens to them through `OnSwitchToggled`.

The design decision is an interface rather than a dispatcher for Interact. Interact is a request from one caller to whichever actor it hit; there is exactly one receiver per press, chosen at runtime. A dispatcher suits the opposite shape, one sender to many listeners. The rejected alternative, a common parent class `BP_Interactable` that every usable thing inherits from, also removes the cast but forces every interactable into one inheritance tree; a door, a pickup and a vehicle would have to share a parent.

### 5.3 After: the Week 3 Character

Open `Reference Viewer` and `Size Map` for `Content/GD/Notes03/Lab03/Blueprints/BP_PlayerCharacter`. The asset registry lists:

| Dependency | Reached through |
|:-----------|:----------------|
| `GD/Shared/Input/IA_Interact`, `IA_Look`, `IA_Move`, `IMC_Default` | Unchanged |
| `GD/Shared/Interfaces/BPI_Interactable` | `Interact (Message)` |

`BP_Door` and the `Cube` mesh are gone, replaced by an interface asset with no meshes and no graph. Compare the two Size Map totals in class. With one door and a cube the difference is small; the point is the shape: with forty interactable classes, each with its own meshes and sounds, the cast version loads all of them with the player, and the interface version still loads one interface.

---

## 6. Common Pitfalls

| Symptom | Cause | Fix |
|:--------|:------|:----|
| An interface message does nothing | The target does not implement the interface, or implements a different asset with the same name | Check `Class Settings > Interfaces` on the target; check which interface asset the message node uses |
| An interface function cannot be added as an event | It has an output, so it must be implemented as a function | Open it from `My Blueprint > Interfaces` |
| A dispatcher is called but nothing reacts | No listener bound, or the bind node never ran | Breakpoint on the bind node; check the array or reference it binds to is set |
| A handler runs several times per change | It was bound more than once, for example inside a repeating event | Bind once at `Event BeginPlay` or when the relationship starts |
| `Bind Event` will not accept a custom event | The event's inputs do not match the dispatcher's | Create the event from the bind node's `Event` pin so it matches |
| A door opens after one of two switches | The decision used the event's value instead of all switches' state, or a switch is missing from the list | Decide from `AreAllSwitchesOn`; check `Switches` on the instance |
| The player loads slowly or is huge in the Size Map | Casts to many gameplay Blueprints | Replace with an interface; recheck the Size Map |

---

## 7. Exercises

1. Dependency audit. Open the Reference Viewer for your group game's player character. Acceptance: a list of every gameplay Blueprint it hard-references, with the node responsible for each, and a proposed mechanism to replace each one or a reason to keep it.
2. Second interactable. Make a `BP_Chest` that implements `BPI_Interactable` and opens its lid on `Interact`. Acceptance: it works with the Week 3 player with no change to the player, and `GetPrompt` returns `Open chest`.
3. Second observer. Add a `BP_Lamp` that binds to one switch's `OnSwitchToggled` and turns a light on and off. Acceptance: no change to `BP_Switch`; the lamp and the door both react to the same switch.
4. Who needs to know. Change the puzzle so the door does not reference `BP_Switch` at all: switches hold a reference to the door and call an interface function on it. Acceptance: it works, and you can state which version you would ship and why, using Section 4.7.
5. Stretch: measure the difference. Create ten interactable Blueprints, each with its own mesh, and a player that casts to all ten. Compare its Size Map with an interface-only player. Acceptance: both totals and a sentence on what that would mean for your game's load time.

---

## 8. Reflective Questions

1. The interface message is silent on non-implementers. Describe a bug in a game you know that silence would hide, and how you would make it visible during development without making it noisy in release.
2. In Lab 3 the door depends on `BP_Switch`. Using the direction rule in Section 4.5, argue whether that dependency is acceptable, and what would make you remove it.
3. Your team has a common parent class that every usable object inherits from. Compare it with `BPI_Interactable` for your project, using one concrete actor that does not fit the parent class.
4. The door decides from all switches' state rather than from `bNowOn`. Give another situation in your game where trusting the latest event would be wrong.

---

## 9. How This Builds

Week 4 reuses `BPI_Interactable` unchanged: pickups implement it, so the player's trace collects them without edits. The `Interactor` input becomes useful when a locked door asks the interactor's inventory component for a key, and the inventory announces changes through its own dispatcher, `OnInventoryChanged`, using the same Observer wiring as the switches. Week 5's HUD binds to `OnInventoryChanged` and `OnPhaseChanged` and finally calls `GetPrompt`.

---

## Glossary

| Term | Definition |
|:-----|:-----------|
| Bind | Subscribe one of your events to another object's Event Dispatcher |
| Blueprint Interface | An asset that lists function signatures with no bodies, which classes can implement |
| Cast | A node that tests an object's class and returns it typed as that class if it matches |
| Direct reference | A variable that holds a specific actor, usually set on the placed instance |
| Event Dispatcher | A list of bound events that its owner runs when it calls the dispatcher |
| Hard reference | A dependency that loads the referenced asset whenever the referencing asset loads |
| Implement | Declare that a class provides an interface's functions, in Class Settings |
| Interface | The pattern of depending on what something can do rather than what class it is |
| Interface message | A call to an interface function on any object, which does nothing if the object does not implement it |
| Observer | The pattern in which a subject announces changes and observers that registered with it react |
| Reference Viewer | An editor tool that shows an asset's dependencies and referencers |
| Size Map | An editor tool that shows the size of an asset together with everything it references |
| Unbind | Remove a previously bound event from a dispatcher |
