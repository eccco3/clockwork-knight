# Backlog

## Art style: the scuttler; cut the minion

### Task description

Build the scuttler in the game's art style the way its grinner is built, on the realistic scuttler's design, after the grinner item lands, and spawn a few in the siege. Delete the minion: `tools/minion/`, `scripts/minion.gd`, its model, its step in `tools/build_models.ps1` and its lines in CLAUDE.md. Deliver turnarounds, clip sheets and a clip.

### Open questions

- None.

### Status

Started.

## Art style: the knight's proportions and face

### Task description

Give the art style's knight the realistic knight's proportions again, in place of her big head and short arms, and fix her face from afar: drawn in the art style, the realistic knight's face read strange at a distance, crowded with black ink lines. Mid-swing her arm must no longer cross her face.

### Open questions

- None.

### Status

Started. The dev: her blade may leave the realistic path; the swing will change later anyway.

## Art style: the last shimmer

### Task description

Lines still step a whole pixel as the camera moves.

### Open questions

- Take temporal anti-aliasing for the last shimmer? It nearly stills the siege but costs 0.55 ms in the worst mob and makes the hall flicker more.

### Status

Waits on the open question.

## Retire the realistic look

### Task description

Once the art style draws the knight, towers, grinner, scuttler and hall, delete the realistic builds and code it no longer wears, fold `styles/folio.gd` and the Style hooks into the game as its one art style, and stop calling it Folio: rename files, folders and docs to plain names. Keep the realistic grinner's design, which the art style's grinner now carries: `tools/folio/figure.py` imports `tools/grinner/body.py` and `head.py`.

### Open questions

- None.

### Status

Waits on the other art style items.


## Lumberyard

### Task description

The ability to convert the lumber node into a lumberyard. Lumberyards have small clockwork lumberjacks, trees that fall and slowly disappear, and regrowing trees where stumps were. In the game's art style.

### Open questions

- None.

### Status

Started. Build on `LumberNode.trees()`, each tree's `form` and `radius`. The dev: the hero converts it through a build menu opened with B near the node; B is free in the input map.

## Cleanup

### Task description

Search the repo for artifacts, tools, code and docs that are no longer used or needed, and delete them, along with their mentions in CLAUDE.md and the build scripts. Known: `Grinner.fights` is unused since the heavy-fog scene was cut. Leave the realistic look's builds to "Retire the realistic look".

### Open questions

- None.

### Status

Waits for a free slot.

## Tech debt

### Task description

Identify and resolve more general tech debt across the repo: duplicated code, tangled or oversized scripts, stale workarounds, fragile build steps, slow tools and gaps in the dev tests. Refactor code and packages for extensibility and single responsibility. Resolve what is safe to fix; list the rest as backlog items.

### Open questions

- None.

### Status

Waits on the cleanup.

## The snake

### Task description

A third enemy: a snake about three times as long as the grinner is tall, slithering in curves tight enough that it spans only the grinner's height. It has a human woman's face with black eyes and no grin. It attacks by spitting black needles straight ahead at a single target, reaching about three times as far as the grinner's pounce. In the game's art style.

### Open questions

- None.

### Status

Waits for a free slot.

## Metal node

### Task description

A second resource, metal, which spawns as a node like the lumber node: a shallow pit holding tannish and grey metal ores. Built in the game's art style, placed on the siege's hill. Like lumber, metal comes only through a building on the node.

### Open questions

- None.

### Status

Waits for a free slot.

## Mine

### Task description

The knight builds a mine on the metal node through the build menu opened with B. Boards reach from the rim into the middle of the pit; small automata descend them to mine the metal, carry it back up and stack it into partially filled boxes round the mine's perimeter. In the game's art style.

### Open questions

- None.

### Status

Waits on the metal node and the lumberyard's build menu.

## Build menu by site

### Task description

B opens a build menu for the node or site the hero faces, offering only what fits it: for now a lumber node offers only a lumberyard, and the metal node (the vein) only a mine. Add tower sites, drawn as cleared sandy ground in the game's art style, on which the hero builds towers through the same menu.

### Open questions

- Does a site offer both the arrow tower and the lobber?

### Status

Waits on the lumberyard's build menu and the open question. The dev: the siege's towers start as empty sites.

## Camps and a dotted landscape

### Task description

Enemies form camps round the landscape's perimeter and wait there, not drawn to the hero at once. Camps, resource nodes and tower sites are dotted about the landscape rather than gathered on the siege's hill.

### Open questions

- Do camps replace the siege's endless spawning, or do waves still come?
- What wakes a camp: the hero coming within some distance, an attack on one of its members, or both?

### Status

Waits on the open questions and the build menu by site.
