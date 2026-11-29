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

## Siege: towers lose their target when the pack is thrown away

### Task description

When `call:spawn` or a style switch frees the waddlers, towers log "!is_inside_tree" errors that frame, likely from aiming at or shooting a freed grinner. Find which tower call does it and have towers drop a target that leaves the tree. Check the log stays clean through `call:spawn` and T.

### Open questions

- None.

### Status

Not started. Seen by the pooling work; not yet confirmed on the code before it.

## Styles: let a style reach ichor, haze and glow

### Task description

A style cannot yet change three things: `Burst`'s ichor drops and splinters keep realistic looks that `dress()` never sees; `dev/siege.gd` sets fog density after `air()`, so a style cannot thin the haze; and glow is off. Let `scripts/style.gd` reach them, then use it in Crystal dawn, whose distance looks milkier than its sketch and whose blasts want glow.

### Open questions

- None.

### Status

Not started. Found by the Crystal dawn build.

## Styles: sketch two anime takes, like Chainsaw Man and like Jujutsu Kaisen

### Task description

The dev wants an anime style in the manner of Chainsaw Man or Jujutsu Kaisen: one take after each show's look, never their content. The first pass (`dev/styles/anime/`) read as reskins of the cel kit's blockouts. Redo both wholeheartedly: figures modelled anew in anime proportion and design, the line, shading, painted backgrounds, cameras, effects and motion of each show, beyond the cel kit where needed. Contact sheet and clips in `dev/shots/styles/anime/`. The dev picks one; it then gets a hill-and-grinner and a knight-and-towers item.

### Open questions

- None.

### Status

Redo under way: the dev found the first pass half-hearted.

## Styles: Pulp, hill and grinner

### Task description

The dev chose this sketch to build: a comic page at sundown, three tones ending in solid spot black, a hot orange rim, depth-and-crease ink lines of varying weight, a dotted sky in red bands; brutish grinners. Sketch: `dev/shots/styles/cel/sheet.png`, `dev/styles/cel/pulp.gd`. Build it as a Style in `styles/` that T takes up in the siege: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best graphics the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET`. Proportions, rig and animation timing are its own. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; queued, three agents at most at once.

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

Not started; queued, three agents at most at once.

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

Not started; queued, three agents at most at once. The engraving takes share shaders: build them one at a time.

## Styles: Gouache dusk, knight and towers

### Task description

Finish the Gouache dusk style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Every sketch kept the realistic oak trestle towers: rethink them. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Styles: Crystal dawn, hill and grinner

### Task description

The dev chose this sketch to build: few large facets in vertex colour under pastel dawn light, wedge-bodied grinners with shard claws, a knight of clean planes, a hill of big mint triangles, long cool shadows. Sketch: `dev/shots/styles/faceted_flat/sheet.png`, `dawn` in `dev/styles/paint_kit/takes.gd`. Build it as a Style in `styles/` that T takes up in the siege: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best graphics the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET`. Proportions, rig and animation timing are its own. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Built: `styles/crystal_dawn.gd`, its grinner by `tools/crystal_dawn/`, 826 triangles; GPU 2.1 ms on the worst mob against realistic 6.6. Shots and clip in `dev/shots/styles/crystal_dawn/`, not yet seen by the dev. Weak: Pounce lands less, fallen grinners lie level on slopes.

## Styles: Crystal dawn, knight and towers

### Task description

Finish the Crystal dawn style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Every sketch kept the realistic oak trestle towers: rethink them. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Styles: Copperplate, hill and grinner

### Task description

The dev chose this sketch to build: black line on cream, the elixir's green the only colour; lines ring every form, swell in shade and cross in the dark, anchored to the meshes. Sketch: `dev/shots/styles/engraving/sheet.png`, `dev/styles/engraving/copperplate.gd`. Build it as a Style in `styles/` that T takes up in the siege: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best graphics the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET`. Proportions, rig and animation timing are its own. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Built: `styles/copperplate.gd`, its grinner by `tools/copperplate/`, 33,536 triangles; GPU 4.6 ms on the worst mob against realistic 6.9. Shots and clip in `dev/shots/styles/copperplate/`, not yet seen by the dev. Weak: death and pounce dip a few cm into the ground; ichor ignores the style.

## Styles: Copperplate, knight and towers

### Task description

Finish the Copperplate style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Every sketch kept the realistic oak trestle towers: rethink them. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Styles: Woodcut, hill and grinner

### Task description

The dev chose this sketch to build: thick key lines, colour washes printed out of register, a ruled border. Sketch: `dev/shots/styles/engraving/sheet.png`, `dev/styles/engraving/woodcut.gd`. Build it as a Style in `styles/` that T takes up in the siege: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best graphics the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET`. Proportions, rig and animation timing are its own. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; queued, three agents at most at once. The engraving takes share shaders: build them one at a time.

## Styles: Woodcut, knight and towers

### Task description

Finish the Woodcut style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Every sketch kept the realistic oak trestle towers: rethink them. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Styles: Chiaroscuro, hill and grinner

### Task description

The dev chose this sketch to build: a night drawing on blue-grey paper, hatched, heightened in white; its hatching must stop swimming in motion. Sketch: `dev/shots/styles/engraving/sheet.png`, `dev/styles/engraving/chiaroscuro.gd`. Build it as a Style in `styles/` that T takes up in the siege: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best graphics the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET`. Proportions, rig and animation timing are its own. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; queued, three agents at most at once. The engraving takes share shaders: build them one at a time.

## Styles: Chiaroscuro, knight and towers

### Task description

Finish the Chiaroscuro style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Every sketch kept the realistic oak trestle towers: rethink them. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; waits on the dev cutting styles once the hill-and-grinner builds are in.

## Styles: Watercolour, hill and grinner

### Task description

The dev chose this sketch to build: sunny; scratchy sepia line, bleeding washes, violet shadow glazes, pear-shaped big-eared grinners; washes must stay put on moving figures. Sketch: `dev/shots/styles/brush/sheet.png`, `dev/styles/brush/watercolour.gd`. Build it as a Style in `styles/` that T takes up in the siege: ground, grass, sky, lighting, screen passes and the grinner, with large effort, the best graphics the siege holds at the cap. Fixed: layout, gameplay sizes, counts, `BUDGET`. Proportions, rig and animation timing are its own. Deliver screenshots, turnarounds and a clip.

### Open questions

- None.

### Status

Not started; queued, three agents at most at once. The engraving takes share shaders: build them one at a time.

## Styles: Watercolour, knight and towers

### Task description

Finish the Watercolour style: the knight and both towers built anew with large effort, their proportions, silhouettes, rigs and animation timing its own, keeping only gameplay sizes and `BUDGET`. Every sketch kept the realistic oak trestle towers: rethink them. Deliver screenshots, turnarounds and a clip.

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
