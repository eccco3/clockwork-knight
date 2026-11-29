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

## Plan the stats with the dev

### Task description

Develop the attributes and derived stats into formulas, with the dev. Physical damage first: how strength, dexterity and luck feed physical damage, critical damage, attack speed and critical chance, how they multiply, where the soft ceilings sit, and how abilities scale from several derived stats. Then magic's own multipliers, without strength improving pure magic builds.

### Open questions

- Does critical chance apply to magic, and does magic get a critical damage of its own?
- Is there mana, separate from stamina, which some skills spend and many magic skills multiply by?

### Status

Not started. Needs the dev; physical damage is the focus for now.

## Plan the Clockmaker with the dev

### Task description

Plan the Clockmaker with the dev in the main chat; this is not a subagent task. She is an ordinary human woman: brilliant, spacey and amnesiac. Her likeness comes from the dev's wife, who will model for reference, aged from about 30 to 55. Decide how her likeness is captured (photo sets, a phone scan or photogrammetry), how she is aged, her build, clothes and voice, and her part in the story. Then split the plan into sculpt, rig, animation and placement items like Rosalyn's.

### Open questions

- Do reference photos and scans stay out of git?
- How does her amnesia show in play?
- What is her name?

### Status

Not started. Needs the dev.

## Plan the opening scene with the dev

### Task description

Plan the game's opening scene with the dev in the main chat; this is not a subagent task. The knight wakes up in the workshop. Decide where she lies, what she sees first, who is there, how control passes to the player, how the scene teaches the controls and how it leads into the hall. Then split the plan into backlog items for the scene, camera, animation and any dialogue.

### Open questions

- Is the waking a cutscene, played, or both?
- Is the Clockmaker there, and does she remember building the knight?
- Does the knight know what she is?

### Status

Not started. Needs the dev; the workshop items build the room.

## Workshop: lamps and bake

### Task description

Light the workshop for close work: bench lamps, hanging lamps and the window daylight. Bake its lighting with the hall's, and give it runtime character lights and shadow handling like the hall's in `scripts/hall.gd`. Check both rooms together through the door. Measure GPU time in each room and looking through the door.

### Open questions

- None.

### Status

Not started. Windows and worn surfaces are built (32 windows with FogLights, about 0.1 ms); the lightmap is a draft, grown to 4096×32768: its import holds about 2 GB, so cut the workshop's texel density or split the lightmap, and the full bake will take longer than 14 minutes. It rebakes the hall, so nothing else may bake at the same time.

## Plan the workshop with the dev

### Task description

Plan the workshop with the dev in the main chat; this is not a subagent task. The dev has new ideas for it. Built so far: walls, 32 windows and worn surfaces, a 54 m workshop and a 12 m apartment (`tools/workshop_shell.py`, whose `WORK` the floor wear follows). Two nave posts at the apartment end stand in its walls. Settle the layout and what fills it, then split the plan into backlog items, replacing the clocks, benches and automata items below if they no longer fit.

### Open questions

- What are the dev's new ideas for the workshop?

### Status

Not started. Needs the dev.

## Workshop: clocks

### Task description

Model original clocks of many kinds for the workshop: longcase, bracket and wall clocks, skeleton clocks, and bare movements on benches in various stages of assembly. Share parts between them so they instance well, give each detail levels, and place them following the layout.

### Open questions

None. Pendulums swing and a few clocks tick audibly: cheap looping animation on a handful of them.

### Status

Not started. Needs the workshop plan.

## Workshop: benches, machines and tools

### Task description

Model original versions of the clockmaker's workbenches, tables, machines and hand tools found in the research, such as lathes, wheel-cutting engines, vises, loupes and parts trays. Place them following the layout, with collision where the knight can touch them, and detail levels throughout.

### Open questions

- None.

### Status

Not started. Needs the workshop plan.

## Workshop: automata, trinkets and budget

### Task description

Model unfinished automata at different stages, from bare mechanism to painted figure, and scatter trinkets, parts and works in progress through the clutter zones. Then measure the finished workshop's GPU time, triangles and draw calls, and bring it within budget with instancing, detail levels and culling.

### Open questions

- None.

### Status

Not started. Needs the clocks, benches and tools.

## Minion: rig and animation

### Task description

Rig the minion simply, with few bones, and hand-key an idle, a march, a spear thrust, a flinch and a death in Blender, played through Godot's AnimationTree like the grinner's so that dozens can run cheaply. Mark the thrust's hit window in the clip. Deliver contact sheets of each.

### Open questions

- None.

### Status

Not started. Better after the dev picks a clockwork variant (or a flavour) from the contact sheet, `build_minion.py -- --sheet`: 36 designs in six flavours, built with `--works flavour:seed` and adopted in `build_models.ps1`. Their wheels may be worth keying.

## Battles: intelligent multi-unit fights

### Task description

Make fights between groups outdoors, along an escort route: waves of minions and grinners advance, meet and fight, with the knight among them. Units pick targets sensibly, hold formation, surround without stacking, and retreat or regroup when losing. Keep it cheap enough for 40 units at 60 fps, for example with staggered thinking and simple avoidance. Record a scripted battle and measure its CPU time.

### Open questions

- None.

### Status

Not started. Needs the minion's animation. Grinners fight the knight (fighters carry `Health`, `Hurtbox`, `Strike`), but stand still while their attacks recharge, and their cost at 40 units is unmeasured.

## Combat: tuning from the dev's playtest

### Task description

The grinners and the knight now fight outdoors (`scripts/grinner.gd`, `player.gd`; numbers in the report of commit "Enemy: grinners fight"). Playtest with the dev and tune: the waddle's 0.29 m/s barely closes on her, the swipe has no clear wind-up, ichor and sparks are specks from the game camera, unaimed attacks follow her facing, and corpses stay. Re-key the waddle or add a run in `tools/grinner` if needed.

### Open questions

- Should grinners run at her, or stay slow and dangerous only in numbers?
- Do corpses fade, sink or stay?

### Status

Not started. Needs the dev's playtest. Also watch Heavy_Combo's overhead swing: at frame 34 her right pauldron lifts about 48 mm for one frame to clear her chest, which may read as a flick.

## Knight: shattering on death

### Task description

When the knight's health runs out, break her apart: armour plates, limbs and clockwork pieces come loose and scatter with simple physics, then settle on the ground before the screen fades. Split her along her existing parts where possible, add a few gears and springs flung from inside, and keep it cheap. Record clips from two angles.

### Open questions

- Does she shatter in place of the collapse, or after kneeling?

### Status

Low priority. Not started. Builds on the collapse and restart from "Enemy: behaviour and combat".

## Rosalyn: blemishes left from her rig

### Task description

Fix what her speech work found but left. A pale streak runs down the skirt's side in Godot: its lighting and normal buffers show wrong normals along the panels' side seam, likely the baked normal map's tangent frame against the exported tangents in `tools/sculpt/bake.py`. A bright square shows by one outer eye corner. The palm's edge creases, probably because the arm's lattice is half the palm's thickness (`body.arm_boxes`); recheck the clasp after. A fully overhead raise bulks the sleeve (`rig.py` weights).

### Open questions

- The dark tick at each outer lid corner is the lash paint running into the corner's crack, which the sleeping lid's raised ends carry. Taper the lash band before the crack, or give the lids unpainted wood?

### Status

Deprioritized: her face and skirt will be remodelled, which may remove these. Evidence in the speech branch's `dev/shots/speech/diag_*` and `dbg_*`.

## Rosalyn: a moving mouth

### Task description

Try two ways for Rosalyn's wooden mouth to move with her speech, where no wood visibly bends. First, lips that part: a jaw bone turns a few degrees, opening the lip parting onto the dark pocket behind it, moving the skin about a millimetre. Second, stop-motion style shapes: a few rigid lacquered lip pieces, swapped or pivoted. Time both to her voice. Deliver both in motion, with sound, beside her still-mouthed speech: close-up videos from Godot's movie writer and a playable scene that switches between the three. The dev picks; if neither works, she keeps the still mouth.

### Open questions

None. Try both: four or five shapes as swapped meshes, and the same shapes as pieces on pivots.

### Status

Deprioritized: waits for the change to her model, which may affect it; a first attempt is on branch `worktree-agent-a657b3d97045922cc`. Speech is built: four 12 s clips (Tell, Ask, Muse, Insist) crossed by her AnimationTree, `Rosalyn.say()` with subtitles, brows as decals on brow bones and `scripts/gaze.gd` turning her head to the knight; she speaks in the hall, T saying her next line. No voice files yet, so a real voice stream is untested.
