---
title: "Lab 4 - Inventory Component and Items"
doc-type: "lab"
module-code: "COMP I8015"
module-title: "3D Game Development"
programme: "BSc (Hons) in Computing in Games Development"
stage: 4
institution: "Dundalk Institute of Technology (DkIT)"
author: "Niall McGuinness"
prerequisites: ["04_composition_and_data.md", "lab_3_interface_and_dispatcher_puzzle.md"]
feeds_into: []
last-updated: "2026-11-27"
---

# Lab 4 - Inventory Component and Items

## 1. Overview

You will build an inventory as an Actor Component, define items as Data Assets, and add pickups that the player collects through the Interact trace from Lab 3. The door from Lab 3 becomes a locked door that asks whoever interacts with it for a key, by looking for an inventory component on them, so it never needs to know the player's class. The result: collect a key, unlock the door.

---

## 2. What You Will Learn

| Skill | You can... |
|:------|:-----------|
| Define data types | Create an enum, a struct and a Data Asset class, and say which job each one does |
| Separate type from instance | Explain why `DA_Item` is a class and `DA_Item_Key` is an asset made from it |
| Compose behaviour | Give the player an inventory by adding a component, not by editing the character's graph |
| Find a capability, not a class | Use `Get Component by Class` on an `Interactor` to reach its inventory |
| Edit array data safely | Change a struct inside an array with `Set Array Elem` and explain why editing a copy does nothing |
| Debug data identity | Find why a door rejects a key that looks correct |

---

## 3. Before You Start

| Item | Check |
|:-----|:------|
| Engine version | Unreal Engine 5.9 |
| Lab 3 | `BP_Door`, `BP_PlayerCharacter` and `BP_CourseGameMode` are in `Content/Student/Lab03/Blueprints`, `BPI_Interactable` in `Content/Student/Lab03/Interfaces`, and `Lvl_Lab03` in `Content/Student/Lab03/Maps`. If they are not finished, copy the same assets from the matching folders in `Content/GD/Notes03/Lab03` |
| Notes | You have read `04_composition_and_data.md`, Section 4 |
| Your folder | You work in `Content/Student/Lab04`, with Blueprints in `Blueprints/`, the inventory in `Components/`, data types in `Data/`, item assets in `Data/Items/`, levels in `Maps/` and extension work in `Extension/`. The finished version in `Content/GD/Notes04/Lab04` uses the same subfolders, with its level in `Levels/`, and is for comparison only |
| Same-named assets | `DA_Item_Key` and the other Week 4 assets also exist in `Content/GD/Notes04/Lab04`. They are different assets with the same names. When a picker offers two, choose the one in `Content/Student/Lab04` |

---

## 4. Plan

Before you open the editor, draw a class diagram on paper with these six boxes and the arrows between them: `E_ItemType`, `DA_Item`, `DA_Item_Key`, `S_ItemStack`, `BPC_Inventory`, `BP_Pickup`. Mark each arrow as "is a", "holds" or "uses". Then add `BP_PlayerCharacter` and `BP_Door`.

```mermaid
classDiagram
    accTitle: Lab 4 plan outline with the relationships left for you to complete
    accDescr: Eight boxes are shown with no connections. They are E_ItemType, DA_Item, DA_Item_Key, S_ItemStack, BPC_Inventory, BP_Pickup, BP_PlayerCharacter and BP_Door. You draw the arrows and label each as is a, holds or uses.
    class E_ItemType
    class DA_Item
    class DA_Item_Key
    class S_ItemStack
    class BPC_Inventory
    class BP_Pickup
    class BP_PlayerCharacter
    class BP_Door
```

Your plan is complete when it answers three questions:

1. Which box would a designer touch to add a new item, and which boxes would they not touch?
2. Which box does `BP_Door` name, and which box does it never name?
3. Where does the count of keys the player carries live?

---

## 5. Steps

### Step 1 - Copy Last Week's Assets

You start from Lab 3 and remove the switches, because this week the door is opened by an item.

1. Create `Content/Student/Lab04` with subfolders `Blueprints`, `Components`, `Data`, `Data/Items` and `Maps`.
2. Duplicate `BP_Door`, `BP_PlayerCharacter` and `BP_CourseGameMode` from `Content/Student/Lab03/Blueprints` into `Content/Student/Lab04/Blueprints`. Duplicate `Lvl_Lab03` from `Content/Student/Lab03/Maps` into `Content/Student/Lab04/Maps` as `Lvl_Lab04`.
3. Set `Default Pawn Class` in the new `BP_CourseGameMode` to `Content/Student/Lab04/Blueprints/BP_PlayerCharacter`. Compile and save.
4. Open `Lvl_Lab04`. Set `World Settings > GameMode Override` to the new `BP_CourseGameMode`. Delete both switches. Replace the door with `Content/Student/Lab04/Blueprints/BP_Door`. Save.

`BPI_Interactable` stays in `Content/Student/Lab03/Interfaces`: it does not change.

**Checkpoint:** press `Play`. You walk and look as before; the door does nothing yet because it has no switches.

### Step 2 - Define the Item Type and the Item Class

An enum is a fixed list of named choices. A Data Asset class is a template for items: it says what every item has, not what any one item is.

1. In `Content/Student/Lab04/Data`, right-click and choose `Blueprint > Enumeration`. Name it `E_ItemType`. Add three enumerators: `Key`, `Part`, `Consumable`. Save.
2. In the same folder, create a `Blueprint Class`. Under `All Classes`, search `PrimaryDataAsset`, pick `Primary Data Asset`, and name it `DA_Item`.
3. Add four variables, each `Instance Editable`, `Category` `Item`:

| Variable | Type | Tooltip |
|:---------|:-----|:--------|
| `DisplayName` | `Text` | `Name shown to the player, for example in pickup prompts.` |
| `ItemType` | `E_ItemType` | `Broad category of the item.` |
| `Mesh` | `Static Mesh` (`Object Reference`) | `Mesh shown by a pickup of this item.` |
| `MaxStack` | `Integer` | `Largest number of this item one inventory slot can hold.` |

4. Compile, set `MaxStack` default to `1`, compile and save.

**Checkpoint:** `DA_Item` compiles with no errors. Its graph is empty: it holds data only.

### Step 3 - Create Two Items

Each item is an asset made from `DA_Item`. Adding an item from now on means adding an asset like these, not writing a graph.

1. In `Content/Student/Lab04/Data/Items`, right-click and choose `Miscellaneous > Data Asset`. Pick `DA_Item` as the class and name the asset `DA_Item_Key`.
2. Open it and set `DisplayName` `Key`, `ItemType` `Key`, `Mesh` the engine `Cone` (tick `Show Engine Content` in the picker), `MaxStack` `1`. Save.
3. Repeat for `DA_Item_Fuse`: `Fuse`, `Part`, engine `Cylinder`, `MaxStack` `5`.

**Checkpoint:** both assets open in a property editor with your values, and their thumbnails show the Data Asset icon.

### Step 4 - Define a Stack

A struct groups values that belong together. A stack is one item plus how many of it.

1. In `Content/Student/Lab04/Data`, right-click and choose `Blueprint > Structure`. Name it `S_ItemStack`.
2. Add a member `Item` of type `DA_Item` (`Object Reference`), from `Content/Student/Lab04/Data`, with tooltip `Which item this stack holds.`
3. Add a member `Count` of type `Integer`, default `1`, tooltip `How many of the item the stack holds.`
4. Delete the default Boolean member the struct started with. Save.

**Checkpoint:** `S_ItemStack` lists exactly two members, `Item` and `Count`.

### Step 5 - Create the Inventory Component

An Actor Component adds a capability to any actor that carries it. The inventory owns its array; nothing else edits it directly.

1. In `Content/Student/Lab04/Components`, create a `Blueprint Class` with parent `Actor Component`. Name it `BPC_Inventory`.
2. Add a variable `Items`: type `S_ItemStack`, container `Array`, `Category` `Inventory`, tooltip `The stacks this inventory holds, one per item type.`
3. Add an Event Dispatcher `OnInventoryChanged` with no inputs.
4. Add a function `FindStackIndex`. Tick `Pure` and `Const`; tooltip `Index of the stack holding Item, or -1 if there is none.` Input `Item` (`DA_Item`), output `Index` (`Integer`). Inside:
   - `For Each Loop` over `Get Items`;
   - in `Loop Body`, `Break S_ItemStack` on `Array Element`, then a `Branch` on its `Item` `==` the input `Item`; `True` goes to a `Return Node` with `Index` from `Array Index`;
   - from `Completed`, a `Return Node` with `Index` `-1`.
5. Compile and save.

**Checkpoint:** `BPC_Inventory` compiles. `FindStackIndex` shows a green pure icon in `My Blueprint`.

### Step 6 - Ask and Add

`HasItem` answers a question and changes nothing, so it is pure. `AddItem` changes the inventory, so it is not.

1. Add a function `HasItem`: `Pure`, `Const`; tooltip `True when the inventory holds at least Count of Item.` Inputs `Item` (`DA_Item`) and `Count` (`Integer`, default `1`), output `bHasItem` (`Boolean`). Inside:
   - `Branch` on `FindStackIndex (Item) < 0`; `True` returns `bHasItem` unticked;
   - `False` returns `Break S_ItemStack` of `Get (a copy)` from `Items` at that index, its `Count` `>=` the input `Count`.
2. Add a function `AddItem` (not pure); tooltip `Adds Count of Item, up to the item MaxStack, then broadcasts OnInventoryChanged.` Inputs `Item` (`DA_Item`) and `Count` (`Integer`, default `1`). Inside:
   - `Branch` on `FindStackIndex (Item) >= 0`;
   - `True`: `Set Array Elem` on `Items` at that index, with `Item` from `Make S_ItemStack`: `Item`, and `Count` = `Min` of (the existing stack's `Count` + `Count`) and the item's `MaxStack`. Leave `Size to Fit` unticked;
   - `False`: `Add` to `Items` a `Make S_ItemStack` with `Item` and `Min (Count, MaxStack)`;
   - after both, `Call OnInventoryChanged`.
3. Compile and save.

`Get (a copy)` returns a copy of the struct, so changing it would change nothing in the array. That is why `AddItem` writes a whole new stack back with `Set Array Elem`.

**Checkpoint:** both functions compile with no errors or warnings. `HasItem` is green (pure); `AddItem` has execution pins.

### Step 7 - Remove

`RemoveItem` refuses to remove what is not there, so a caller can trust its result.

1. Add a function `RemoveItem`; tooltip `Removes Count of Item if the inventory holds that many, then broadcasts OnInventoryChanged. Returns false and changes nothing otherwise.` Inputs `Item` and `Count` (default `1`), output `bRemoved` (`Boolean`). Inside:
   - `Branch` on `HasItem (Item, Count)`; `False` returns `bRemoved` unticked;
   - `True`: take the stack's `Count` at `FindStackIndex (Item)`, then `Branch` on `existing - Count > 0`: `True` sets the element to `Make S_ItemStack (Item, existing - Count)`; `False` uses `Remove Index`;
   - then `Call OnInventoryChanged` and return `bRemoved` ticked.
2. Compile and save.

**Checkpoint:** `BPC_Inventory` has four functions and one dispatcher, and compiles with no errors and no warnings.

### Step 8 - Give the Player an Inventory

This is composition: the player gains inventory behaviour without one new node in its graph.

1. Open `Content/Student/Lab04/Blueprints/BP_PlayerCharacter`.
2. In `Components`, click `Add`, search `BPC_Inventory`, and add it. Name it `Inventory`.
3. Compile and save.

**Checkpoint:** `Components` lists `Inventory`. The player's `Event Graph` is unchanged from Lab 3.

### Step 9 - Build the Pickup

A pickup is any actor that implements `BPI_Interactable`, so the trace from Lab 3 collects it without changes.

1. In `Content/Student/Lab04/Blueprints`, create a `Blueprint Class` with parent `Actor` named `BP_Pickup`. Add a `Static Mesh` component `PickupMesh` with `Location` Z `40` and `Scale` `0.4`, and leave its mesh empty.
2. Add `Item` (`DA_Item`, `Instance Editable`, `Category` `Pickup`, tooltip `The item this pickup gives. Its mesh is shown on the pickup.`) and `Count` (`Integer`, `Instance Editable`, `Category` `Pickup`, tooltip `How many of the item this pickup gives.`). Compile, set `Count` default to `1`.
3. In the `Construction Script`, `Branch` on `Is Valid (Item)`; `True` runs `Set Static Mesh` on `PickupMesh` with `New Mesh` from the item's `Mesh`.
4. In `Class Settings`, add `BPI_Interactable` from `Content/Student/Lab03/Interfaces`. Implement `GetPrompt` as `Format Text` `Pick up {Name}` with `Name` from the item's `DisplayName`.
5. Add `Event Interact`. From `Interactor`, add `Get Component by Class` with `Component Class` `BPC_Inventory`. `Branch` on `Is Valid` of the result; `True` calls `AddItem` on it with `Item` and `Count`, then `Destroy Actor`.
6. Compile and save.

**Checkpoint:** drag a `BP_Pickup` into the level and set its `Item` to your `DA_Item_Key`: the cone appears at once, without pressing `Play`.

### Step 10 - Lock the Door

The door asks the interactor for an inventory and checks it for one item. It never names the player's class.

1. Open `Content/Student/Lab04/Blueprints/BP_Door`. Delete `HandleSwitchToggled`, its `Set bIsOpen`, `NOT` and `Branch` nodes, the `For Each Loop` and bind node after `Set Play Rate`, the `Switches` variable, and the `AreAllSwitchesOn` function. Keep `DoorTimeline`.
2. Add `RequiredItem` (`DA_Item`, `Instance Editable`, tooltip `The item the interactor must carry to unlock this door.`), `bConsumeItem` (`Boolean`, `Instance Editable`, tooltip `If true, unlocking removes one RequiredItem from the interactor inventory.`) and `bIsUnlocked` (`Boolean`, tooltip `True once the door has been unlocked; after that it opens and closes freely.`), all in `Category` `Door`.
3. In `Class Settings`, add `BPI_Interactable`. Add `Event Interact`:
   - get the interactor's `BPC_Inventory` with `Get Component by Class`;
   - `Branch` on `bIsUnlocked`; `False` goes to `Branch` on `Is Valid (inventory)`, then `Branch` on `HasItem (RequiredItem, 1)`; on `True`, if `bConsumeItem`, call `RemoveItem (RequiredItem, 1)`, then `Set bIsUnlocked` ticked;
   - after that check (from both `bIsUnlocked` paths), `Branch` on `bIsUnlocked`: `True` sets `bIsOpen` to `NOT bIsOpen`, then `Branch` on `NOT bIsOpen`: `True` to `DoorTimeline` `Reverse`, `False` to `Play`.
4. Implement `GetPrompt`: `Branch` on `bIsUnlocked`; `True` returns `Use door`; `False` returns `Format Text` `Locked: needs {Name}` with the required item's `DisplayName`.
5. Compile and save.

**Checkpoint:** `BP_Door` compiles with no errors. In the `Content Browser`, the `Reference Viewer` for `BP_Door` shows `BPI_Interactable`, `BPC_Inventory` and `DA_Item`, and no `BP_PlayerCharacter`.

### Step 11 - Build the Level and Test

1. In `Lvl_Lab04`, select the door and set `RequiredItem` to `Content/Student/Lab04/Data/Items/DA_Item_Key`.
2. Place two `BP_Pickup` actors away from the door: `Pickup_Key` with `DA_Item_Key`, and `Pickup_Fuse` with `DA_Item_Fuse` and `Count` `2`.
3. Save and press `Play`.

**Checkpoint:** `E` on the door does nothing. Collect the fuses: they vanish, and the door still does nothing. Collect the key, then press `E` on the door: it opens. Press `E` again: it closes.

### Step 12 - Diagnose a Key That Does Not Work

This step plants a fault that every graph review would pass, because the graphs are correct.

1. Select the door and set `RequiredItem` to `Content/GD/Notes04/Lab04/Data/Items/DA_Item_Key` (the finished project's key, not yours). Save.
2. Press `Play`, collect your key, and press `E` on the door.

Symptom: the key pickup vanishes, but the door stays locked.

Diagnose it. You choose where to break and what to watch:

- A breakpoint (`F9`) on the door's `HasItem` call, or inside `HasItem` or `FindStackIndex`.
- While paused, hover `RequiredItem`, the `Items` array, and each stack's `Item`, and compare the full paths.

Write down your hypothesis before you press `Play` again. When you have the cause, set `RequiredItem` back to your own `DA_Item_Key`, remove your breakpoints, and save.

**Checkpoint:** you can state the two paths you compared and why two assets with the same name are different items.

---

## 6. Debugging and Pitfalls

| Symptom | Likely cause | How to confirm | Fix |
|:--------|:-------------|:---------------|:----|
| The pickup vanishes but the door stays locked | `RequiredItem` is a different asset with the same name | Breakpoint in `FindStackIndex`; compare `Item` paths | Pick the item from your own `Data/Items` folder |
| `E` on a pickup does nothing | The pickup does not implement `BPI_Interactable`, or the player has no `Inventory` component | Breakpoint on `Event Interact`; then on `Is Valid` | Add the interface; add `BPC_Inventory` to the player |
| The pickup shows no mesh | `Item` is empty, or the Construction Script does not set the mesh | Select the placed pickup; check `Item` | Assign `Item`; connect `Set Static Mesh` in the Construction Script |
| The count never goes up | `AddItem` edits the copy from `Get (a copy)` instead of writing back | Breakpoint after `AddItem`; hover `Items` | Use `Set Array Elem` with a new stack |
| Stacks go above `MaxStack` | `Min` is missing or uses the wrong value | Call `AddItem` twice; hover the new `Count` | Clamp with `Min (existing + Count, MaxStack)` |
| `RemoveItem` removes items the inventory does not have | The `HasItem` check is missing | Call it on an empty inventory | Return false when `HasItem` is false |
| The door is "Accessed None" in the log when a non-player interacts | No `Is Valid` check after `Get Component by Class` | Read the `Output Log` | Branch on `Is Valid (inventory)` |
| `DoorTimeline` disappeared | It was deleted with the switch chain | `Components` no longer lists it | Undo, or rebuild it as in Lab 1 Step 5 |
| The struct has an extra Boolean member | The default member was not deleted | Open `S_ItemStack` | Delete it |

---

## 7. Production Checklist

| Requirement | Done |
|:------------|:-----|
| `E_ItemType`, `DA_Item` and `S_ItemStack` are in `Content/Student/Lab04/Data`, and the two items in `Data/Items` | |
| `BPC_Inventory` (in `Components`), `BP_Pickup`, `BP_Door`, `BP_PlayerCharacter` and `BP_CourseGameMode` compile with no errors and no warnings | |
| `FindStackIndex` and `HasItem` are pure; `AddItem` and `RemoveItem` call `OnInventoryChanged` | |
| The player gained an inventory only by adding a component | |
| `BP_Door` does not reference `BP_PlayerCharacter` | |
| The door's `RequiredItem` is your own `DA_Item_Key`; no breakpoints remain | |

---

## 8. Extension

1. **A third item with no graph edits.** Create `DA_Item_Battery` (`Consumable`, engine `Sphere`, `MaxStack` `3`) and place a pickup of 2 batteries. Acceptance: it shows a sphere and collects into the inventory, and you changed no Blueprint.
2. **Health component.** In `Content/Student/Lab04/Extension`, build `BPC_Health`: `MaxHealth` (`Float`, `Instance Editable`, default `100`), `Health`, dispatcher `OnHealthChanged` (`NewHealth`, `Delta`), functions `ApplyDamage`, `Heal`, a pure `IsDead`, and a private `ChangeHealth` that clamps between 0 and `MaxHealth` and calls the dispatcher only when the value changes. Store the old health in a local variable before you set the new one. Acceptance: 30 damage from 100 gives 70; 500 damage gives 0 and `IsDead` true; healing 500 gives 100; and you can explain why reading the old health from a pure `Get Health` after the `Set` gives a delta of 0.

---

## 9. Reflective Questions

1. A designer wants a "Red Key" that opens only red doors. List every asset that changes and every asset that does not, and compare that with what it would take if items were Blueprints with their own graphs.
2. The door checks the interactor for `BPC_Inventory`. An NPC that carries one could now open doors. Is that a feature or a bug in your game, and where would you put the rule if it is a bug?
3. Items are compared by asset identity. When would you rather compare by `ItemType` or `DisplayName`, and what would you lose?
4. Week 2 kept the player's input set-up in the character. Using what you built today, argue whether input handling should also be a component.

---

## 10. How This Builds

Week 5 adds a HUD widget that binds to `OnInventoryChanged`, so it updates only when the inventory changes, and calls `GetPrompt` on whatever the player is looking at. A game state then tracks the game phase, and a win trigger behind the locked door ends the level. Keep `BPC_Inventory` and the item assets: the HUD reads them unchanged.
