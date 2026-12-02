# Backlog

## Art style: the scuttler; cut the minion

### Task description

Build the scuttler in the game's art style the way its grinner is built, on the realistic scuttler's design, after the grinner item lands. Delete the minion: `tools/minion/`, `scripts/minion.gd`, its model, its step in `tools/build_models.ps1` and its lines in CLAUDE.md. Deliver turnarounds, clip sheets and a clip.

### Open questions

- None.

### Status

Waits for a free slot.

## Art style: the knight's arm and the last shimmer

### Task description

Mid-swing the art style's knight's arm crosses her face: her blade follows the realistic knight's path, which with her big head and short arms holds her hand at face height. Tilting or rising her head only moves the crossing. Lines still step a whole pixel as the camera moves.

### Open questions

- May her blade leave the realistic path during the blow, or should her proportions change?
- Take temporal anti-aliasing for the last shimmer? It nearly stills the siege but costs 0.55 ms in the worst mob and makes the hall flicker more.

### Status

Waits on the open questions.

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

- None.

### Status

Waits for a free slot. The dev: lumber comes only through a lumberyard; the hero can't chop the node.

## Lumberyard

### Task description

The ability to convert the lumber node into a lumberyard. Lumberyards have small clockwork lumberjacks, trees that fall and slowly disappear, and regrowing trees where stumps were. In the game's art style.

### Open questions

- None.

### Status

Waits on the lumber node. The dev: the hero converts it through a build menu opened with B near the node; B is free in the input map.
