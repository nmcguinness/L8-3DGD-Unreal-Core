---
title: "04 - Composition and Data"
doc-type: "note"
module-code: "COMP I8015"
module-title: "3D Game Development"
programme: "BSc (Hons) in Computing in Games Development"
stage: 4
institution: "Dundalk Institute of Technology (DkIT)"
author: "Niall McGuinness"
prerequisites: ["03_communication_and_decoupling.md"]
feeds_into: []
last-updated: "2026-11-27"
---

# 04 - Composition and Data

Lab: [Lab 4 - Inventory Component and Items](../../labs/Blueprints/lab_4_inventory_component_and_items.md)

## Key Concepts

1. **Add a capability, do not inherit it** - a component gives any actor a feature without changing its class.
2. **A component belongs to its owner** - it is created, ticks and is destroyed with the actor that carries it.
3. **Find the component, not the class** - `Get Component by Class` asks "do you have an inventory?" instead of "are you the player?".
4. **An enum is a closed list** - use it when the set of choices is fixed and code branches on them.
5. **A struct is a value** - copying it copies the data, so editing a copy changes nothing.
6. **Separate the type from the thing** - a Data Asset class says what an item has; each asset says what one item is.
7. **New content should be data, not code** - adding an item should mean adding an asset, with no graph edits.
8. **Identity is the asset, not the name** - two assets called `DA_Item_Key` are two different items.
9. **Pick the data container by who edits it** - Data Assets for designer-authored objects, Data Tables for many similar rows.
10. **Keep data where its editors can reach it** - values a designer tunes belong in assets or instance settings, not inside graphs.

---

## 1. Framing Question

How do I add a feature to ten actors without writing it ten times?

Vevox poll: "Your game needs health on the player, three enemy types and breakable crates. Where would you write the health logic?"

---

## 2. What You Will Learn

| Skill | You can... |
|:------|:-----------|
| Choose composition | Decide between a parent class and a component for a shared feature, and justify it |
| Build a component | Create an Actor Component with its own data, functions and dispatcher |
| Reach a component | Use `Get Component by Class` and `Is Valid` to find a capability on any actor |
| Model data | Choose between an enum, a struct, a Data Asset and a Data Table for a given job |
| Apply Type Object | Separate an item's definition from the things that use it |
| Handle value types | Change a struct stored in an array without losing the change |

---

## 3. Why This Matters

Group games collect features that many actors need: health, inventory, interaction, damage, saving. The first instinct is a parent class: `BP_Character_Base` with health, then `BP_Enemy_Base` below it, then a crate that needs health but is not a character. Inheritance trees force unrelated things to share ancestors, and every change to a parent risks every child.

Data has the same problem from the other side. If each item is a Blueprint with its own graph, a designer cannot add a potion without a programmer. Splitting behaviour into components and content into data assets is what lets a team of five work on fifty actors without editing each other's files.

---

## 4. Core Ideas

### 4.1 Inheritance and Composition

**Inheritance** makes a new class that is a kind of an existing one, sharing its components and graph. **Composition** builds an actor from parts, each part adding one capability.

| Question | Inheritance | Composition |
|:---------|:------------|:------------|
| Relationship | "is a" | "has a" |
| Sharing a feature across unrelated actors | Forces a common ancestor | Add the component to each |
| Changing the feature | Edit the parent; every child is affected | Edit the component; every carrier is affected |
| Mixing features | One parent per class | Any number of components |
| Good for | A true family, such as door variants | Capabilities: inventory, health, interaction |

Lab 3 used inheritance correctly: `BP_TimedSwitch` really is a kind of switch. Lab 4 uses composition: the player has an inventory, and so could an NPC or a chest.

### 4.2 Actor Components

An **Actor Component** is a Blueprint (`BPC_`) that adds data and behaviour to any actor it is added to. It has its own variables, functions and dispatchers, and its own `Event BeginPlay`. It has no transform; a **Scene Component** adds one, for things that need a position, such as a camera.

A component lives and dies with its owner. It can reach that owner with `Get Owner`, but should rarely need to: the inventory works the same on any actor.

Other actors find a component by its class:

```mermaid
flowchart LR
    accTitle: The door finds the interactor's inventory by class
    accDescr: The door's Interact event receives the Interactor pawn. Get Component by Class with BPC_Inventory returns the inventory or nothing. If Is Valid passes, the door calls HasItem with its RequiredItem. The door never names the player's class.
    I[Interactor pawn] --> G[Get Component by Class -<br>BPC_Inventory]
    G --> V{Is Valid}
    V -->|yes| H[HasItem RequiredItem]
    V -->|no| X[Do nothing]
```

`Get Component by Class` returns the first component of that class, or nothing. Always check `Is Valid` before using it, because the interactor may not carry one. This is the same idea as the interface in Week 3: the door depends on a capability (`BPC_Inventory`), not on who has it.

### 4.3 Enums

An **enum** (`E_`) is a named, closed list of values, such as `E_ItemType` with `Key`, `Part` and `Consumable`. Use one when the list is fixed at design time and graphs branch on it with `Switch on E_ItemType` or compare it with `==`.

Do not use an enum for a list designers will keep extending (every item in the game). Each new value means editing the enum and every switch on it. That list belongs in data assets instead (Section 4.5).

### 4.4 Structs

A **struct** (`S_`) groups values that belong together into one type. `S_ItemStack` holds an `Item` and a `Count`. Use `Make S_ItemStack` to build one and `Break S_ItemStack` to read its members.

A struct is a **value type**: assigning one copies it. The array node `Get (a copy)` returns a copy of the element, so setting a member on the result changes the copy and leaves the array untouched.

```mermaid
flowchart LR
    accTitle: Why AddItem writes a whole stack back into the array
    accDescr: Get a copy from Items at the stack's index gives a separate S_ItemStack. Reading its Count and adding to it does not change the array. AddItem instead makes a new S_ItemStack with the new count and writes it back with Set Array Elem at the same index.
    A[Items array] -->|Get a copy| C[Copy of stack]
    C -->|Break: Count| N[Count + added, clamped<br>to MaxStack]
    N --> M[Make S_ItemStack]
    M -->|Set Array Elem at index| A
```

`Get (a ref)` exists for in-place edits, but writing a new value back with `Set Array Elem` makes the change explicit and is easier to read in a review.

### 4.5 Data Assets

A **Data Asset** is an asset that holds data and no behaviour. You define its shape with a Blueprint class whose parent is `Primary Data Asset` (here `DA_Item`), then create any number of assets from that class (here `DA_Item_Key`, `DA_Item_Fuse`).

| Layer | Asset | Holds | Who edits it |
|:------|:------|:------|:-------------|
| Type | `DA_Item` (Blueprint class) | The list of fields every item has | A programmer, rarely |
| Instance | `DA_Item_Key`, `DA_Item_Fuse` | One item's values | A designer, often |
| User | `BP_Pickup`, `BP_Door`, `BPC_Inventory` | A reference to an item | Nobody, when a new item is added |

Variables hold a reference to the asset, not a copy of its values, so every pickup and door that names `DA_Item_Key` sees the same item. Comparing two item references compares asset identity: `Content/GD/Notes04/Lab04/Data/Items/DA_Item_Key` and `Content/Student/Lab04/Data/Items/DA_Item_Key` are different items, however alike they look. Lab 4 Step 12 is built on that.

`Primary Data Asset` adds an identity the engine's Asset Manager can use to find and load assets by type. Week 6 uses that for soft references and asynchronous loading.

### 4.6 Data Tables

A **Data Table** stores many rows of one struct, edited as a spreadsheet or imported from CSV. Each row has a name and the struct's fields.

| Use a Data Asset when | Use a Data Table when |
|:----------------------|:----------------------|
| Each entry is a distinct object other assets reference directly (a key, a weapon) | Entries are many similar rows looked up by name (wave stats, dialogue lines, level-up costs) |
| Entries may have different subclasses or references to meshes and sounds | Entries share one flat struct |
| Designers edit entries one at a time | Designers edit in bulk or in a spreadsheet tool |

The inventory uses Data Assets because pickups and doors hold direct references to specific items. A table of enemy stats per difficulty level would suit a Data Table.

### 4.7 The Type Object Pattern

**Type Object** is the pattern of describing kinds of things with data objects instead of subclasses. Instead of `BP_Key`, `BP_Fuse` and `BP_Battery` as three classes, there is one `BP_Pickup` class and three `DA_Item` assets. The pickup asks its item for a mesh and a name; the inventory asks it for a stack limit.

```mermaid
classDiagram
    accTitle: Type Object in the Lab 4 inventory
    accDescr: DA_Item defines DisplayName, ItemType, Mesh and MaxStack. DA_Item_Key and DA_Item_Fuse are instances of DA_Item. BP_Pickup holds one DA_Item reference and a Count. S_ItemStack holds one DA_Item reference and a Count. BPC_Inventory holds an array of S_ItemStack.
    class DA_Item {
      DisplayName
      ItemType
      Mesh
      MaxStack
    }
    class BP_Pickup {
      Item
      Count
    }
    class S_ItemStack {
      Item
      Count
    }
    class BPC_Inventory {
      Items
    }
    DA_Item <|.. DA_Item_Key : instance
    DA_Item <|.. DA_Item_Fuse : instance
    BP_Pickup --> DA_Item
    S_ItemStack --> DA_Item
    BPC_Inventory --> S_ItemStack
```

The cost is that items cannot each run their own logic: a battery that recharges a torch needs a graph somewhere. When that happens, put the behaviour in the thing that uses the item (the torch), or give `DA_Item` a field that points to a behaviour, rather than making items subclasses again.

### 4.8 Where Data Should Live

| Data | Place | Why |
|:-----|:------|:----|
| What an item is (name, mesh, stack size) | The item's Data Asset | Shared by every user; one place to change |
| How many a pickup gives, which key a door needs | Instance Editable variables on the placed actor | A level decision, made per instance |
| What the player carries | `BPC_Inventory` on the player | Owned by the carrier, lives with it |
| A fixed set of categories | An enum | Graphs branch on it |
| How a door opens | The door's graph | Behaviour, not data |

If a designer must open a graph to change a number, the number is in the wrong place.

---

## 5. Worked Example

The demo adds a new item to the game without editing any Blueprint. The finished assets are `DA_Item_Battery` and `Lvl_Notes04` in `Content/GD/Notes04/Demo/`.

### 5.1 Create the Item

1. In `Content/GD/Notes04/Demo`, create a Data Asset of class `DA_Item` named `DA_Item_Battery`.
2. Set `DisplayName` `Battery`, `ItemType` `Consumable`, `Mesh` the engine `Sphere`, `MaxStack` `3`.

### 5.2 Use It

1. In `Lvl_Notes04` (a copy of `Lvl_Lab04`), place a `BP_Pickup` named `Pickup_Battery` and set `Item` to `DA_Item_Battery` and `Count` to `2`. The sphere appears at once, because the pickup's Construction Script reads the item's `Mesh`.
2. Press `Play`, look at the sphere and press `E`. In the demo build, the inventory then held `Battery` with a count of 2.

No graph was opened. `BP_Pickup` already knew how to show any item's mesh and give any item to any inventory; `BPC_Inventory` already knew how to stack any item up to its `MaxStack`.

### 5.3 The Decision

The rejected alternative is a `BP_BatteryPickup` subclass with its own mesh and its own Interact logic. It works for one item. With thirty items it means thirty classes to keep in step with every change to pickups. The Type Object version means one class and thirty assets, and a designer can make the thirty-first without asking anyone.

The cost is visible too: an item that needs behaviour of its own does not fit. That is a reason to keep item behaviour in the systems that use items, not a reason to go back to one class per item.

---

## 6. Common Pitfalls

| Symptom | Cause | Fix |
|:--------|:------|:----|
| An inventory change does not stick | A struct was edited through `Get (a copy)` | Write a new value back with `Set Array Elem`, or edit through `Get (a ref)` |
| A door rejects a key that looks identical | The two references point to different assets with the same name | Compare full paths; pick the asset from the intended folder |
| "Accessed None" when something without an inventory interacts | `Get Component by Class` returned nothing and was used without a check | `Is Valid` before using the component |
| A health or score change reports a delta of 0 | The old value was read through a pure `Get` after the `Set` changed it | Store the old value in a local variable first |
| Adding an item means editing an enum and several switches | The enum is being used as the list of items | Keep the enum for fixed categories; make items Data Assets |
| A component's value is shared by every instance | It was set on the class defaults instead of the placed actor's component | Set it on the instance, or make it Instance Editable on the owner |
| A struct has an unexpected Boolean member | The default member of a new struct was left in | Delete it |

---

## 7. Exercises

1. Inheritance audit. List every parent Blueprint class in your group game and its children. Acceptance: for each, state whether the relationship is "is a" or "has a", and propose one feature to move into a component.
2. Health anywhere. Add `BPC_Health` (Lab 4 Extension 2) to a crate and to the player. Acceptance: one damage source damages both with the same call, and neither actor's graph names the other.
3. Item categories. Use `ItemType` to make keys stack only to 1 and consumables to 10 without changing any Data Asset. Acceptance: say why this is worse than `MaxStack` per item, and when it would be better.
4. Data Table. Build a Data Table of three door difficulty settings (open speed, open angle, required item) and make a door read its row by name at `Event BeginPlay`. Acceptance: changing a row changes the door without opening `BP_Door`.
5. Stretch: inventory UI data. Design the data a HUD would need from `BPC_Inventory` for an icon grid. Acceptance: a list of fields added to `DA_Item` or the component, with the reason each lives where it does.

---

## 8. Reflective Questions

1. A teammate proposes `BP_Interactable_Base` as a parent for every usable actor, holding the prompt text and an inventory. Using Sections 4.1 and 4.2, argue what should be a parent class, a component, an interface and data.
2. Items are compared by asset identity. Describe a bug in a game you know where two "identical" items behaved differently, and which comparison would have avoided it.
3. Your designer wants a key that is used up when it opens a door, and another that is not. Where does that rule belong: the item, the door, or the inventory? Defend your choice.
4. When would a Data Table have been a better choice than Data Assets for Lab 4, and what would you give up?

---

## 9. How This Builds

Week 5 builds `WBP_HUD`, which binds to `OnInventoryChanged` to redraw only when the inventory changes, and calls `GetPrompt` on whatever the player is looking at. The game's phases become an enum, `E_GamePhase`, with one function that changes phase, so the closed-list rule from Section 4.3 applies directly. Week 6 spawns pickups from `DA_Item` assets in a pool and uses the `Primary Data Asset` identity for asynchronous loading.

---

## Glossary

| Term | Definition |
|:-----|:-----------|
| Actor Component | A Blueprint that adds data and behaviour to any actor it is added to, with no transform |
| Composition | Building an actor from parts, each adding one capability |
| Data Asset | An asset that holds data and no behaviour, made from a Data Asset class |
| Data Table | An asset holding many named rows of one struct |
| Enum | A named, closed list of values |
| Inheritance | Making a class that is a kind of an existing class and shares its contents |
| Primary Data Asset | A Data Asset class whose assets the Asset Manager can identify and load by type |
| Scene Component | A component with a transform, which can be attached to other scene components |
| Struct | A type that groups several values into one, copied by value |
| Type Object | The pattern of describing kinds of things with data objects instead of subclasses |
| Value type | A type whose data is copied when assigned, so changing a copy leaves the original unchanged |
