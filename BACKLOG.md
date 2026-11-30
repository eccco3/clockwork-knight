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

## Test lower render scale

### Task description

After baking, measure real play at render scales 100%, 85%, 75%, 67% and 50% with each upscaler Godot offers: plain stretching, FSR 1, and FSR 2 with multisampling off. Record GPU time, power, temperature after five minutes from a cool start, and frame pacing. Save matching screenshots to `dev/shots/` for the dev to judge. Recommend one setting and apply it only with the dev's agreement.

### Open questions

- Is it still needed? The art style's worst mob takes 2.4 ms of GPU time, below the 3.5 ms where 43 W was seen.

### Status

Not started. Realistic real play took 6.9 ms and 71 W with baked lighting.

## Plan the run with the dev

### Task description

Keep settling the run's design with the dev in the main chat; this is not a subagent task. Then split the plan into backlog items: the escort area and payload, the retinue and their AI, the captains, items, level-ups and attributes, the curves, and the headless simulation with its bot playing the knight.

### Open questions

- None yet.

### Status

Planning with the dev. The run's shape, sides, commands and growth are settled.
