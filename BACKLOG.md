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

## Tech debt: CLAUDE.md

### Task description

Prune `CLAUDE.md` to what most sessions need. Cut what few sessions use, and what a session will read anyway when it needs it, such as a script's header, a tool's arguments or a scene's metadata. Keep what a session could not find unaided, or would get wrong without being told. Where a pruned line holds a fact found nowhere else, move it into the file it concerns.

### Open questions

- None.

### Status

Waits until the other tech debt and native style items have rewritten their parts of `CLAUDE.md`.

## Native style: the knight

### Task description

Build the knight for the game's art style as if it had always been its style. Decide her colour regions and face in `tools/knight/` at build time instead of repainting realistic materials and `face_paint.png` while the game runs, and size her sculpted detail for ink lines. Keep her proportions and outfit. Drop the Style hooks and shader paths that only converted her. Audit the folders you touch for tech debt as you go: duplicated prose, oversized scripts, stale workarounds, fragile or slow builds, and DEV.md's "code over comments". Keep or delete `tools/knight/preview_head.py`, an unreferenced face-sculpt turnaround.

### Open questions

- None.

### Status

Waits on retiring the realistic look.

## Native style: the enemies' tools

### Task description

Give each enemy one place for its design and build. Today the grinner and scuttler are designed in `tools/grinner/` and built by the art style's `tools/folio/`. Gather each figure's design and build together, with a shared toolkit behind them, and drop what only bridged the two. Audit `tools/grinner/`, `tools/sculpt/` and the enemies' builds for tech debt as you go: duplicated prose, oversized scripts, stale workarounds, fragile or slow builds, and DEV.md's "code over comments".

### Open questions

- None.

### Status

Waits on retiring the realistic look.

## Native style: the hall

### Task description

Build and light the hall for the game's art style directly, instead of baking it as a realistic scene and repainting the bake (`styles/folio/hall.gd`). Drop the Style hooks and code that only converted it.

### Open questions

- None.

### Status

Waits on retiring the realistic look.

## The snake

### Task description

A third enemy: a snake about three times as long as the grinner is tall, slithering in curves tight enough that it spans only the grinner's height. It has a human woman's face with black eyes and no grin, and an unstriped body the colour of her skin. It attacks by spitting black needles straight ahead at a single target, reaching about three times as far as the grinner's pounce. In the game's art style.

### Open questions

- None.

### Status

Stopped partway to save usage; its unfinished work is in `.claude/worktrees/agent-a814b2936336e7bd3`.

## The mine's design

### Task description

The mine (`scripts/mine.gd`, `tools/folio/pithead.py`, `miner.py`) is the agent's own design, as the dev asked: a clockwork crane on a stone plinth on the pit's rim lets a kibble down into the pit, three clockwork miners pick the ores and lob the lumps in, and the crane winds it up, swings it round and tips it into an ore bin, whose heap grows with the stock. Change it as the dev wishes once he has seen it.

### Open questions

- Does the design suit the dev?

### Status

Waits on the dev's playtest.

## Workers' steering

### Task description

The lumberjacks and miners (`scripts/worker.gd`) steer by summing pushes away from and round each obstacle, which cancel out in a gap too narrow for them, so they squeeze through it: in the dev tests a miner walking between an ore and another miner brushes past it about once every two minutes. Let them go round a tight pair of obstacles as one, or find a short way round.

### Open questions

- None.

### Status

Waits for a free slot.

## Prices and starting stock

### Task description

Buildings now cost lumber, all in `Stock.PRICES` (`scripts/stock.gd`), which the build menu shows and charges: lumberyard 10, mine 15, arrow tower 12, lobber tower 18. She starts with 10 (`Stock.START`): her first lumberyard, and no tower, so she cannot spend her way out of ever affording one. At about 5.6 lumber a minute, a tower takes two to three minutes' felling; all seven siege sites, about eighteen. A mine yields about 17 metal a minute, which nothing costs yet. Retune once the dev has played it.

### Open questions

- Do these prices and the starting stock suit the dev?
- Do the mine's price and yield suit him, and what should metal buy?

### Status

Waits on the dev's answer.

## Camps: pace, pursuit and the end

### Task description

Grinners walk 30% faster everywhere, woken or not. Buildings (towers, the lumberyard, the mine) get Health and can be destroyed. When she flees far enough from a woken camp, it turns on her buildings instead. The siege starts over once every camp falls. She is now mortal in the siege by default (`dev/siege.gd`'s `mortal`). Towers may shoot sleeping camps within reach, waking them. Camp props have no collision. Smarter enemy behaviour is a later task.

### Open questions

- None.

### Status

Waits on the snake, which moves the grinner's fighting into `scripts/enemy.gd`.

## Camps: groups round a chest

### Task description

A camp wakes 20% nearer: `Camp.wake` (`scripts/camp.gd`) drops from 18 to 14.4 metres. Camps stop looking like camps: no fire, stones, logs or seats, just a group of enemies standing round a chest. Once its group has fallen, F (the `use` action) opens the chest: 10 lumber for now, added to `Stock`. Each nearer camp has 20% fewer walking grinners: about nine instead of eleven or twelve (`dev/siege.gd`'s `CAMPERS`). Each keeps one scuttler; the camp without one gains one (`SCUTTLERS` 4 to 5).

### Open questions

- None.

### Status

Waits on the snake, which moves the grinner's fighting into `scripts/enemy.gd`.

## Stronger camps

### Task description

Add a few stronger camps (say three), each four walking grinners, two scuttlers and two snakes round a chest. They stand on a wider circle centred on the hill than the nearer camps' (`dev/siege.gd`'s `CAMPS`, about 35 metres out), at angles of their own between them.

### Open questions

- None.

### Status

Waits on the snake and on Camps: groups round a chest.

## Grinner pits

### Task description

A second kind of enemy source: pits in the ground that every so often send out a walking grinner. Each walks toward the clockwork core on the hill top, and attacks whatever it meets on the way (her, her buildings) rather than making only for the core.

### Open questions

- None.

### Status

Waits on the snake and on The clockwork core.

## The clockwork core

### Task description

The top of the siege's hill becomes the clockwork core: a very intricate tower, the goal the grinner pits' grinners walk toward. Its design is the agent's own take, in the game's art style.

### Open questions

- None.

### Status

Waits for a free slot.

## Lumberjacks and a second grove

### Task description

In the dev's playtest the jacks felled one tree, then stood waiting until it had half regrown before starting on a second. They should go straight on to another standing tree, idling only when none is left to fell (`scripts/lumberyard.gd`, `lumber_node.gd`; the jacks walk and work through `worker.gd`, which the mine's miners share). Add a second grove halfway down the siege's hill (`dev/siege.gd`), below the clockwork core, where she can build another lumberyard.

### Open questions

- None.

### Status

Waits for a free slot.

## The sprint's form

### Task description

Refine the knight's sprint (`scripts/knight.gd`, `scripts/player.gd`). Her arms swing more forward and back and a little less side to side. She leans forward a little more. She can slow down much faster when she stops or turns around: today `SPRINT_DECEL` makes her shed speed gently from a full sprint.

### Open questions

- None.

### Status

Low priority: waits for a free slot.
