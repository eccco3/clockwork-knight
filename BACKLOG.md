# Backlog

## Retire the realistic look

### Task description

Once the art style draws the knight, towers, grinner, scuttler and hall, delete the realistic builds and code it no longer wears (it paints the realistic knight, so keep hers), fold `styles/folio.gd` and the Style hooks into the game as its one art style, and stop calling it Folio: rename files, folders and docs to plain names. Keep the realistic grinner's design, which the art style's grinner now carries: `tools/folio/figure.py` imports `tools/grinner/body.py` and `head.py`.

### Open questions

- None.

### Status

Next: starts once the snake, the build menu by site and the metal node have landed, since each edits `styles/folio.gd`.


## Tech debt: game scripts

### Task description

Audit `scripts/` for tech debt: duplicated prose, tangled or oversized scripts, stale workarounds and gaps in the dev tests. Refactor for extensibility and single responsibility. Audit DEV.md's "code over comments": where a comment explains what code does, let clearer names, constants and functions say it, keeping comments for why. Behaviour and looks stay the same. Resolve what is safe; list the rest, including debt shared with other portions, as backlog items.

### Open questions

- None.

### Status

Waits on the snake, which moves the grinner's code into `scripts/enemy.gd`.

## Tech debt: character tools

### Task description

Audit `tools/sculpt/`, `tools/knight/` and `tools/grinner/` for tech debt: duplicated prose, tangled or oversized scripts, stale workarounds, fragile build steps, slow builds and gaps in the dev tests. Refactor for extensibility and single responsibility. Audit DEV.md's "code over comments": where a comment explains what code does, let clearer names, constants and functions say it, keeping comments for why. Behaviour and looks stay the same. Resolve what is safe; list the rest, including debt shared with other portions, as backlog items. Keep or delete `tools/knight/preview_head.py`, an unreferenced but working turnaround of the knight's face sculpt.

### Open questions

- None.

### Status

Waits on the snake.

## Tech debt: styles, builders and dev tests

### Task description

Audit `styles/`, `builders/`, `dev/` and `addons/` for tech debt: duplicated prose, tangled or oversized scripts, stale workarounds, fragile or slow dev tests and gaps in the dev tests. Refactor for extensibility and single responsibility. Audit DEV.md's "code over comments": where a comment explains what code does, let clearer names, constants and functions say it, keeping comments for why. Behaviour and looks stay the same. Resolve what is safe; list the rest, including debt shared with other portions, as backlog items.

### Open questions

- None.

### Status

Waits on retiring the realistic look, which folds `styles/folio.gd` into the game.

## Tech debt: building and hall tools

### Task description

Audit `tools/folio/`, `tools/tower/`, the hall tools and the top-level `tools/` scripts for tech debt: duplicated prose, tangled or oversized scripts, stale workarounds, fragile build steps, slow builds and gaps in the dev tests. Refactor for extensibility and single responsibility. Audit DEV.md's "code over comments": where a comment explains what code does, let clearer names, constants and functions say it, keeping comments for why. Behaviour and looks stay the same. Resolve what is safe; list the rest, including debt shared with other portions, as backlog items.

### Open questions

- None.

### Status

Waits on retiring the realistic look, which renames `tools/folio/`.

## The snake

### Task description

A third enemy: a snake about three times as long as the grinner is tall, slithering in curves tight enough that it spans only the grinner's height. It has a human woman's face with black eyes and no grin, and an unstriped body the colour of her skin. It attacks by spitting black needles straight ahead at a single target, reaching about three times as far as the grinner's pounce. In the game's art style.

### Open questions

- None.

### Status

Stopped partway to save usage; its unfinished work is in `.claude/worktrees/agent-a814b2936336e7bd3`.

## Mine

### Task description

The knight builds a mine on the metal node through the build menu opened with B. Boards reach from the rim into the middle of the pit; small automata descend them to mine the metal, carry it back up and stack it into partially filled boxes round the mine's perimeter. In the game's art style.

### Open questions

- None.

### Status

Waits for a free slot after retiring the realistic look. Build on `scripts/metal_node.gd`: `ores()`, `take()`, `middle()`, `rim_at()`, `lane()`; and on `scripts/build_menu.gd`, giving `MetalNode` a `title`. The dev: the boards and boxes are only an idea; the mine may look however works best.

## Spending lumber

### Task description

Lumber pays for every building: towers on their sites, the lumberyard, and later the mine. Choose the costs, show them in the build menu, and refuse a build she cannot afford. The HUD already counts lumber.

### Open questions

- None.

### Status

Waits for a free slot.

## The lumberyard's tuning

### Task description

The lumberyard now stands within the grove (`scripts/lumberyard.gd`): a small open woodshed in the gap on the rim, its front to the middle; three lumberjacks chop each tree from behind; it falls out of the round, fading away before it lands, for three lumber, a tree about every 32 seconds. Choices the dev has not made: the trees fade rather than being shorter; the middle tree, hemmed in, is never felled; in the siege the shed stands a quarter turn round the grove from the way to the summit.

### Open questions

- Keep these, or change any?

### Status

Waits on the open question.

## Camps: pace, pursuit and the end

### Task description

Grinners walk 30% faster everywhere, woken or not. Buildings (towers, the lumberyard, later the mine) get Health and can be destroyed. When she flees far enough from a woken camp, it turns on her buildings instead. The siege starts over once every camp falls. She is now mortal in the siege by default (`dev/siege.gd`'s `mortal`). Towers may shoot sleeping camps within reach, waking them. Camp props have no collision. Smarter enemy behaviour is a later task.

### Open questions

- None.

### Status

Waits on the snake, which moves the grinner's fighting into `scripts/enemy.gd`.

## The sprint's form

### Task description

Refine the knight's sprint (`scripts/knight.gd`, `scripts/player.gd`). Her arms swing more forward and back and a little less side to side. She leans forward a little more. She can slow down much faster when she stops or turns around: today `SPRINT_DECEL` makes her shed speed gently from a full sprint.

### Open questions

- None.

### Status

Low priority: waits for a free slot.
