# Backlog

## Art style: the last shimmer

### Task description

Lines still step a whole pixel as the camera moves.

### Open questions

- Take temporal anti-aliasing for the last shimmer? It nearly stills the siege but costs 0.55 ms in the worst mob and makes the hall flicker more.

### Status

Waits on the open question.

## Retire the realistic look

### Task description

Once the art style draws the knight, towers, grinner, scuttler and hall, delete the realistic builds and code it no longer wears (it paints the realistic knight, so keep hers), fold `styles/folio.gd` and the Style hooks into the game as its one art style, and stop calling it Folio: rename files, folders and docs to plain names. Keep the realistic grinner's design, which the art style's grinner now carries: `tools/folio/figure.py` imports `tools/grinner/body.py` and `head.py`.

### Open questions

- None.

### Status

Next: starts once the snake, the build menu by site and the metal node have landed, since each edits `styles/folio.gd`.


## Tech debt

### Task description

Identify and resolve more general tech debt across the repo: duplicated code, tangled or oversized scripts, stale workarounds, fragile build steps, slow tools and gaps in the dev tests. Refactor code and packages for extensibility and single responsibility. Resolve what is safe to fix; list the rest as backlog items. The cleanup left `tools/knight/preview_head.py`, an unreferenced but working turnaround of the realistic knight's face sculpt: keep it as a tool or delete it.

### Open questions

- None.

### Status

Waits on the snake, as the dev decided.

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

The lumberyard gathers about five lumber a minute into a count on the HUD, and nothing spends it yet. Decide and build what lumber is for, and give build and the menu's picks a gamepad binding (the pad's B already rolls).

### Open questions

- What does lumber buy, and at what cost: towers, the yard itself (free now), something else?
- Should grinners attack the lumberjacks or the yard?

### Status

Waits on the open questions.

## Lumberyard within the node

### Task description

Build the lumberyard within the lumber node itself instead of beside it: the woodshed, lumberjacks, felling, logs and regrowth all inside the grove's round. This may mean rethinking the lumberyard's design, for example a smaller shed among the trees or none at all.

### Open questions

- None.

### Status

Waits for a free slot.

## Camps: the charge and the end

### Task description

Camps (`scripts/camp.gd`) wake at 18 m, and woken grinners walk about 1.3 m/s, so they take 8 to 10 s to reach her; they chase her to the end and never go home. Campers stand and mill, with no sitting clip. The siege never ends once every camp falls. Camp props have no collision.

### Open questions

- Shorten the wake distance, or speed woken grinners up?
- Should a woken camp give up and go home when she flees far enough?
- Should the siege end in a win once every camp falls?

### Status

Waits on the open questions. The dev: towers may shoot sleeping camps within reach, waking them.

## The sprint's tuning

### Task description

The sprint landed with choices the dev has not made: the pad sprints on LB; a full bar lasts five seconds of sprinting (`SPRINT_COST` in `scripts/player.gd`); she reaches full speed in about 1.6 s; once the bar runs dry she sprints again only when Shift is pressed afresh. DESIGN.md ties sprint acceleration and top speed to Dexterity and Agility, which `SPRINT_ACCEL` and `SPRINT_SPEED` would carry.

### Open questions

- Keep these, or change any?

### Status

Waits on the open question.

## The sprint's form

### Task description

Refine the knight's sprint (`scripts/knight.gd`, `scripts/player.gd`). Her arms swing more forward and back and a little less side to side. She leans forward a little more. She can slow down much faster when she stops or turns around: today `SPRINT_DECEL` makes her shed speed gently from a full sprint.

### Open questions

- None.

### Status

Low priority: waits for a free slot.
