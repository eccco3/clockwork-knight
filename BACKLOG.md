# Backlog

## Retire the realistic look

### Task description

Once the art style draws the knight, towers, grinner, scuttler and hall, delete the realistic builds and code it no longer wears (it paints the realistic knight, so keep hers), fold `styles/folio.gd` and the Style hooks into the game as its one art style, and stop calling it Folio: rename files, folders and docs to plain names. Keep the realistic grinner's design, which the art style's grinner now carries: `tools/folio/figure.py` imports `tools/grinner/body.py` and `head.py`.

### Open questions

- None.

### Status

Ready: the snake, the build menu and the metal node have landed.


## Tech debt: styles, builders and dev tests

### Task description

Audit `styles/`, `builders/`, `dev/` and `addons/` for tech debt: duplicated prose, tangled or oversized scripts, stale workarounds, fragile or slow dev tests and gaps: nothing tests the build menu, `Player.make_way()` or her death, and orbit-camera shots vary in the frame meter's band. Refactor for extensibility and single responsibility. Audit DEV.md's "code over comments": where a comment explains what code does, let clearer names, constants and functions say it, keeping comments for why. Behaviour and looks stay the same. Resolve what is safe; list the rest, including debt shared with other portions, as backlog items.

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

## The mine's design

### Task description

The mine (`scripts/mine.gd`, `tools/folio/pithead.py`, `miner.py`) is the agent's own design, as the dev asked: a clockwork crane on a stone plinth on the pit's rim lets a kibble down into the pit, three clockwork miners pick the ores and lob the lumps in, and the crane winds it up, swings it round and tips it into an ore bin, whose heap grows with the stock. Change it as the dev wishes once he has seen it.

### Open questions

- Does the design suit the dev?

### Status

Waits on the dev's playtest.

## The snake's tuning

### Task description

The snake (`scripts/snake.gd`) is in: 40 health, spitting volleys of three 6-damage needles from up to 15 m every 4 to 5 seconds, each needle staggering her. Six snakes sit in the three stronger camps, two each (`dev/siege.gd`'s `STRONG_SNAKES`). The stronger camps add about 0.5 ms of main-thread time; trimming her 52-bone skeleton may win it back.

### Open questions

- Do her health, damage, range, aim and the stagger per needle suit the dev once he has played her?
- Her turn is now 2.2; she still trails a knight sprinting round her close, and stops turning mid-spit.

### Status

Waits on the dev's answer.

## The needles' steam: its look

### Task description

Each needle's steam (`scripts/steam.gd`, `styles/folio/steam.gdshader`) now lingers 0.5 s (`Needles.LINGERS`) so the dev can see it. Tune its look to what the dev asks once he has. It outlives the needle on a strike; perhaps it should stop there. Steam's own defaults for `lingers` and `most` are dead, as `Needles` sets both.

### Open questions

- How should the steam look, now that it can be seen?

### Status

Waits on the dev's playtest.

## Prices and starting stock

### Task description

Buildings now cost lumber, all in `Stock.PRICES` (`scripts/stock.gd`), which the build menu shows and charges: lumberyard 10, mine 15, arrow tower 12, lobber tower 18. She starts with 10 (`Stock.START`): her first lumberyard, and no tower, so she cannot spend her way out of ever affording one. Since the jacks stopped resting, a lumberyard yields about 13 lumber a minute (two groves, about 28), and each camp's chest 10: a tower takes about a minute's felling. A mine yields about 17 metal a minute, which nothing costs yet. Retune once the dev has played it.

### Open questions

- Do these prices and the starting stock suit the dev?
- Do the mine's price and yield suit him, and what should metal buy?

### Status

Waits on the dev's answer.

## Camps: pace, pursuit and the end

### Task description

Grinners walk 30% faster everywhere, woken or not. Her buildings (towers, lumberyards, mines) and the clockwork core get Health and can be destroyed; the core's fall ends the run. Camp and pit enemies share one rule in `scripts/enemy.gd`: they fight her when she is near, else fall on whichever of her buildings is in sight, as pit raiders (`raiding`) already do. A woken camp she flees far enough from turns raider. The siege starts over once every camp falls. She is mortal in the siege by default (`dev/siege.gd`'s `mortal`). Towers may shoot sleeping camps within reach, waking them.

### Open questions

- None.

### Status

Ready: enemies' shared behaviour is in `scripts/enemy.gd`.

## Obstacles: steering and sight

### Task description

Enemies steer round the clockwork core (`ClockworkCore.way_round()`) but slide along towers, trees, woodsheds and camps' chests, and pit raiders crowd the core's corners. Lumberjacks and miners (`scripts/worker.gd`) sum pushes round each obstacle, which cancel in a gap too narrow for them, so they squeeze through. Give enemies and workers one shared way round obstacles that goes round a tight pair as one. Towers' sight still counts woodsheds and trees as blocking though their missiles fly through them: make sight and missiles agree.

### Open questions

- None.

### Status

Started on Opus, xhigh.

## The knight's two swings

### Task description

Remove the knight's third swing, `Sword_Regular_C`, so her ground combo is two swings, A then B, and B ends it. Drop it from `scripts/player.gd`'s `SWINGS`, `FREE_AT` and `COSTS`, `scripts/knight.gd`'s `BLOWS`, and the clips `tools/knight/build_knight.py` keeps, unless something else plays it. Check B's recovery reads as a finish and that nothing else leans on a three-swing combo.

### Open questions

- None.

### Status

Ready.

## Code review

### Task description

A script, `tools/review.ps1`, that has an Opus agent at medium effort review a branch's change against `main` for code quality and fix what it finds, in the change or the code round it: god objects, tight coupling, leaky abstractions, duplicated logic, speculative generality, swallowed errors, unmanaged shared state and races, magic numbers and strings, deep inheritance, missing debug tooling, a big ball of mud, and comments saying what code does or no longer does. Each backlog agent runs it on its branch before finishing. Behaviour and looks stay the same.

### Open questions

- None.

### Status

Started on Opus, medium.

## Tech debt: game scripts, second pass

### Task description

What the first pass left for other items. Split `player.gd`'s 130-line `_physics_process` (stick speeds, state machine, lean) and `knight.gd`'s `_setup_extras` (rig extras, grip, carry and leg masks). Give each knight swing one entry (clip, cost, hit windows, when she is free, what follows), as `Enemy.ATTACKS` does, not four tables across `player.gd` and `knight.gd`. Make the workers' jobs in `works.gd`, `lumberyard.gd` and `mine.gd` small classes. Give arrows, bombs and blasts one base for their MultiMesh rings; one helper for hand-built static bodies, whose `Works.solid` comment wrongly says missiles strike it. Grinner repeats Enemy's defaults. Name `app.gd`'s harness test.

### Open questions

- None.

### Status

Waits on Obstacles: steering and sight.

## Tech debt: enemies

### Task description

`scripts/enemy.gd` is one 600-line class of 38 functions: sleeping in camp, waking, raiding, steering, fighting, climbing out of pits and burying. Split it into parts with one responsibility each, so `grinner.gd`, `snake.gd`, camps and pits use only what they need. Behaviour and looks stay the same; `dev/waddler.tscn`, `scuttler.tscn`, `snake.tscn` and the siege prove it. Update `CLAUDE.md`.

### Open questions

- None.

### Status

Waits on Obstacles: steering and sight and Camps: pace, pursuit and the end, which edit it.

## Tech debt: the siege

### Task description

`dev/siege.gd` is not a test: it is the game, 748 lines placing the core, camps, pits, groves, veins and tower sites, with the dev harness's calls and tallies mixed in. Move the siege into `scenes/` and `scripts/`, split into modules with one responsibility each (layout, camps, pits, resources, the run), and leave in `dev/` only what tests it. Behaviour and looks stay the same. Update `CLAUDE.md` and the playtest picker.

### Open questions

- None.

### Status

Waits on The pits farther out, Obstacles: steering and sight and Camps: pace, pursuit and the end, which edit it.

## Pit raiders' follow-ups

### Task description

Grinner pits (`scripts/grinner_pit.gd`) send raiders to the core. A raider that stops at an arrow tower stands inside its 3.5 m least reach, where it cannot be shot. Making a grinner costs a frame about 2 ms; make the pits' few ahead of need. Pits send only walking grinners; perhaps scuttlers too. At 116 m a raider walks about 6.5 minutes to the core, so at one every 24 s a pit the cap of 12 fills and the pits stall: retune `CAP`, `EVERY` and `FIRST`. Pit 3's walk passes a metre inside two camps' wake circles.

### Open questions

- Do the pits' places, pace and cap suit the dev? Is a 6.5-minute first arrival right, or should raiders walk faster?

### Status

Waits on the dev's playtest.

## The sprint's stop

### Task description

The knight's sprint now pumps her arms forward and back and leans her further (`tools/knight/sprint.py`'s `TWIST`, `SWING`, `FORWARD`, `SPREAD`, `LEAN`), and she brakes hard stopping or turning round (`player.gd`'s `SPRINT_BRAKE`). Her hard stop passes through the ordinary locomotion blend; a braking, planted-foot pose would sell it. Her sword arm pumps about half as much as her free arm, as she carries the sword. Turns just under `CORNER_MAX` still swing round at speed.

### Open questions

- Does the new sprint suit the dev, and which of these does he want?

### Status

Waits on the dev's playtest.
