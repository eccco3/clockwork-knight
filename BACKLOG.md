# Backlog

## Test lower render scale

### Task description

After baking, measure real play at render scales 100%, 85%, 75%, 67% and 50% with each upscaler Godot offers: plain stretching, FSR 1, and FSR 2 with multisampling off. Record GPU time, power, temperature after five minutes from a cool start, and frame pacing. Save matching screenshots, standing and mid-swing, to `dev/shots/` for the dev to judge. Recommend one setting and apply it only with the dev's agreement.

### Open questions

- Is a softer picture acceptable if baking alone does not reach the cooler range?

### Status

Not started. Real play at the 60 fps cap now takes 6.9 ms of GPU time and 71 W with baked lighting; the live lighting took 8.9 ms and 76 W in the same test. The driver lowers the GPU clock below about 6.5 ms, and earlier tests reached 43 W only near 3.5 ms. Before baking, with plain stretching: 67% gave 72 W and 78 Ãƒâ€šÃ‚Â°C; 50% gave 43 W and 70 Ãƒâ€šÃ‚Â°C.

## Siege: cheaper grinner animation steps

### Task description

Halve the main thread's 0.07 ms per animated grinner step, 0.04 ms of it the AnimationTree: strip constant tracks from the grinner's clips, cut bones from its 50 where the eye won't miss them, or both. Measure the siege's mob before and after with `call:census` and the perf events.

### Open questions

- None.

### Status

Stopped by the dev: the styles may replace the realistic grinner's animation. Unfinished work sits on branch `worktree-agent-acaf02137d1409f1e`.

## Styles: let a style reach ichor, haze and glow

### Task description

A style cannot yet change three things: `Burst`'s ichor drops and splinters keep realistic looks that `dress()` never sees; `dev/siege.gd` sets fog density after `air()`, so a style cannot thin the haze; and glow is off. Let `scripts/style.gd` reach them, then use it in the built styles.

### Open questions

- None.

### Status

Under way on Opus high, for Gouache dusk, Pulp and Folio.

## Styles: Jujutsu Kaisen, hill and grinner

### Task description

The dev chose this sketch to build: in the manner of Jujutsu Kaisen's look, never its content or setting: two-tone cel paint under heavy ink, hard cyan and red edge light on a deep indigo night, cursed-energy blasts in flat ink-edged shapes, black-and-white impact frames, motion on twos. Sketch: `dev/shots/styles/anime/jjk/sheet.png`, `dev/styles/anime/jjk/`. Build it as a Style in `styles/` for the siege's T: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET` with outline passes. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; queued.

## Styles: Jujutsu Kaisen, knight and towers

### Task description

Finish the Jujutsu Kaisen style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Take the show's line, shading, light and motion, not its setting: the sketch's shrine towers are a starting point to rethink. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Styles: Chainsaw Man, hill and grinner

### Task description

The dev chose this sketch to build: in the manner of Chainsaw Man's look, never its content or setting: a muted grade, a thin warm line, one hard warm shade, a white rim, painted cumulus, charring fireballs, held drawings, low long lenses. No modern setting: poles, wires, modern clothes. Sketch: `dev/shots/styles/anime/csm/sheet.png`, `dev/styles/anime/csm/`. Build it as a Style in `styles/` for the siege's T: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET` with outline passes. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; queued.

## Styles: Chainsaw Man, knight and towers

### Task description

Finish the Chainsaw Man style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Take the show's line, shading, light and motion, not its setting: no scaffolding, tarps or other modern dress from the sketch. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Styles: Pulp, hill and grinner

### Task description

The dev chose this sketch to build: a comic page at sundown, three tones ending in solid spot black, a hot orange rim, depth-and-crease ink lines of varying weight, a dotted sky in red bands; brutish grinners. Sketch: `dev/shots/styles/cel/sheet.png`, `dev/styles/cel/pulp.gd`. Build it as a Style in `styles/` that T takes up in the siege: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best graphics the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET`. Proportions, rig and animation timing are its own. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Built: `styles/pulp.gd`, its grinner by `tools/pulp/`, a knuckle-walking brute, 8,660 triangles, 21 bones; GPU 2.4 ms on the worst mob against realistic 6.6. Shots and clip in `dev/shots/styles/pulp/`. Weak: lines thin at distance with few creases, a stiff pounce, the lobber's haze dots print over legs, the knight's teal tabard near the grinners' teal.

## Styles: Pulp, knight and towers

### Task description

Finish the Pulp style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Start from the sketch's riveted iron tripods. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Styles: Folio, hill and grinner

### Task description

The dev chose this sketch to build: in the manner of Blue Prince's look, never its content: muted flat colour keyed to one deep blue, one soft shadow tone, uneven ink outlines and hatching in the shade, anchored to surfaces. Sketch: `dev/shots/styles/draughted/sheet.png`, `dev/styles/draughted/`. Build it as a Style in `styles/` that T takes up in the siege: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best graphics the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET`. Proportions, rig and animation timing are its own. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Built: `styles/folio.gd`, its grinner by `tools/folio/`, a storybook goblin in a knitted cap, 12,160 triangles, 25 bones; GPU 2.4 ms on the worst mob against realistic 6.6. Shots and clip in `dev/shots/styles/folio/`. Weak: haze pools float on slopes, hits throw realistic spray, cross-hatching reads as netting up close, the distant trees are alike, the repainted knight and towers busy at a distance.

## Styles: Folio, knight and towers

### Task description

Finish the Folio style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Start from the sketch's half-timbered follies. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Styles: Gouache dusk, hill and grinner

### Task description

The dev chose this sketch to build: lank, stooping grinners with dragging claws, a slender knight, spindly towers, backlit by a low sun; flat gouache tones, orange rims, teal ground in contour bands. Sketch: `dev/shots/styles/painterly_hand/sheet.png`, `gouache` in `dev/styles/paint_kit/takes.gd`. Build it as a Style in `styles/` that T takes up in the siege: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best graphics the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET`. Proportions, rig and animation timing are its own. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Built: `styles/gouache_dusk.gd`, its grinner by `tools/gouache_dusk/`, 5,000 triangles, 25 bones; GPU 1.6 ms on the worst mob against realistic 6.6. Shots and clip in `dev/shots/styles/gouache_dusk/`. Weak: a near blast tints the mob, bomb trails read as dots, poplars pale.

## Styles: Gouache dusk, knight and towers

### Task description

Finish the Gouache dusk style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Every sketch kept the realistic oak trestle towers: rethink them. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Plan the run with the dev

### Task description

Keep settling the run's design with the dev in the main chat; this is not a subagent task. Then split the plan into backlog items: the escort area and payload, the retinue and their AI, the captains, items, level-ups and attributes, the curves, and the headless simulation with its bot playing the knight.

### Open questions

- None yet.

### Status

Planning with the dev. The run's shape, sides, commands and growth are settled.
