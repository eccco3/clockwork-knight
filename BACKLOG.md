# Backlog

## Art style: the scuttler; cut the minion

### Task description

Build the scuttler in the game's art style the way its grinner is built, on the realistic scuttler's design, after the grinner item lands. Delete the minion: `tools/minion/`, `scripts/minion.gd`, its model, its step in `tools/build_models.ps1`, its use in `dev/crowd.gd` and its lines in CLAUDE.md. Deliver turnarounds, clip sheets and a clip.

### Open questions

- None.

### Status

Waits for a free slot.

## Art style: weak points

### Task description

Fix the art style's known faults: the lobber's hatched haze pools float off slopes; cross-hatching reads as netting up close; the distant round trees all look alike; steep lobs kink away from the trebuchet's sling, which neither tips with the aim; steep crossbow shots pass through its rail; tower plinths stand outside their collision; the grinner's hair reads as a cap and its shoulders pinch when raised; the knight's arm crosses her face mid-swing; the hall's lamp patches are blotchy; ink lines and hatching shimmer as the camera moves; spawning grinners hitch frames. Keep the GPU time. Deliver before-and-after shots.

### Open questions

- None.

### Status

Waits for a free slot.

## Cut the heavy-fog outdoors scene

### Task description

Delete `scenes/outdoors.tscn` and whatever only it uses, keeping `scripts/outdoors.gd`, which the siege extends, and moving `dev/crowd.gd` onto the siege's hill or cutting it. Update CLAUDE.md.

### Open questions

- None.

### Status

Waits for a free slot.

## Retire the realistic look

### Task description

Once the art style draws the knight, towers, grinner, scuttler and hall, delete the realistic builds and code it no longer wears, fold `styles/folio.gd` and the Style hooks into the game as its one art style, and stop calling it Folio: rename files, folders and docs to plain names. Keep the realistic grinner's design, which the art style's grinner now carries: `tools/folio/figure.py` imports `tools/grinner/body.py` and `head.py`.

### Open questions

- None.

### Status

Waits on the other art style items.

## Lumber node

### Task description

A group of five to six trees clustered in a radius of darkened earth, which serves as a node to harvest lumber from. Built in the game's art style, placed on the siege's hill.

### Open questions

- Can the hero harvest the node directly, such as by chopping, or only through a lumberyard? No resource or inventory system exists yet.

### Status

Waits on the open question.

## Lumberyard

### Task description

The ability to convert the lumber node into a lumberyard. Lumberyards have small clockwork lumberjacks, trees that fall and slowly disappear, and regrowing trees where stumps were. In the game's art style.

### Open questions

- No building system exists yet: how does the hero convert the node (a key near it, a build menu, a cost in resources)?

### Status

Waits on the lumber node and the open question.
