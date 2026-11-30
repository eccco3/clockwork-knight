# Backlog

## Art style: the grinner's own design

### Task description

The dev chose Folio (`styles/folio.gd`) as the game's art style and keeps its line, shading, light and animation, but not its grinner's design: no knitted cap, long nose, big ears or belly. Rebuild `tools/folio/`'s grinner to the realistic grinner's design (`tools/grinner/`: proportions, head, face, hands, silhouette), drawn in the art style and moving with Folio's clips and timing. Keep `BUDGET` and gameplay sizes. Deliver turnarounds beside the realistic grinner's, siege shots and a clip.

### Open questions

- None.

### Status

Running.

## Art style: the knight

### Task description

Build the knight anew in the game's art style (`styles/folio.gd`), with large effort: proportions, silhouette, rig and animation timing its own, keeping only gameplay sizes, her moves' timing in play and `BUDGET`. Today she wears the realistic model repainted, which reads busy at a distance. Deliver turnarounds, contact sheets of her clips, siege shots and a clip.

### Open questions

- None.

### Status

Running.

## Art style: the towers

### Task description

Build both towers anew in the game's art style (`styles/folio.gd`), with large effort: proportions, silhouettes, rigs and animation timing their own, keeping only gameplay sizes, firing points and `BUDGET`. Start from the sketch's half-timbered follies, `dev/shots/styles/draughted/sheet.png`. Today they wear the realistic oak trestles repainted, which read busy at a distance. Deliver turnarounds, siege shots and a clip.

### Open questions

- None.

### Status

Running.

## Art style: power and heat

### Task description

Measure real siege play in the art style at full render scale, at the 60 fps cap, as the realistic look was measured: GPU time, power and temperature after five minutes from a cool start, and frame pacing, on the worst mob too. Measure only while nothing else loads the machine (`quiet.py --timing` waits for that). If it sits in the cool range, near 43 W, the render-scale test is cut; otherwise recommend the scales and upscalers to try.

### Open questions

- None.

### Status

Running. Realistic real play took 6.9 ms, 71 W; 43 W came only near 3.5 ms. The art style's worst mob takes 2.4 ms.

## Art style: the hall, without the workshop

### Task description

Cut the workshop: return the hall to how it stood before it, at ff7746d (the workshop came in at 078631d), dropping the east doors, the workshop, the apartment corner and `tools/workshop_shell.py`, and keeping later work that isn't the workshop's. Then draw the hall in the game's art style, with large effort: its materials, baked lamps, live fire and the figures in it, keeping its layout. Rebake. Deliver screenshots from the playtest's views and a clip.

### Open questions

- None.

### Status

Waits for a free slot.

## Art style: the scuttler; cut the minion

### Task description

Build the scuttler in the game's art style the way its grinner is built, on the realistic scuttler's design, after the grinner item lands. Delete the minion: `tools/minion/`, `scripts/minion.gd`, its model, its step in `tools/build_models.ps1`, its use in `dev/crowd.gd` and its lines in CLAUDE.md. Deliver turnarounds, clip sheets and a clip.

### Open questions

- None.

### Status

Waits for a free slot and the grinner.

## Art style: weak points

### Task description

Fix the art style's known faults: the lobber's hatched haze pools float off slopes; cross-hatching reads as netting up close; the distant round trees all look alike. Keep the GPU time. Deliver before-and-after shots.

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

Once the art style draws the knight, towers, grinner, scuttler and hall, delete the realistic builds and code it no longer wears, fold `styles/folio.gd` and the Style hooks into the game as its one art style, and stop calling it Folio: rename files, folders and docs to plain names. Keep the realistic grinner's design, which the art style's grinner now carries.

### Open questions

- None.

### Status

Waits on the other art style items.

## Plan the run with the dev

### Task description

Keep settling the run's design with the dev in the main chat; this is not a subagent task. Then split the plan into backlog items: the escort area and payload, the retinue and their AI, the captains, items, level-ups and attributes, the curves, and the headless simulation with its bot playing the knight.

### Open questions

- None yet.

### Status

Planning with the dev. The run's shape, sides, commands and growth are settled.
