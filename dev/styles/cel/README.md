# Cel sketches

Four cel-shaded takes on the siege, each a `<take>.gd` on `stage.gd`, which extends `../paper_ink_kit/stage.gd`. `tools\styles\cel.ps1` photographs them (and `../draughted`) hidden through `../paper_ink_kit/sketch.tscn take=cel/<take>` into `dev/shots/styles/cel/`, then lays out `sheet.png` with `sheet.tscn`, which prints each take's `TITLE`, `IDEA` and `BUILD`.

`cel.gdshader` cuts one directional light into flat tones, with tinted shade, a rim and surface-anchored hatching. `hull.gdshader` draws outlines as inverted hulls, built by `stage.gd`'s `hull_of`. `finish.gdshader` is the screen pass: sky by view direction, air, and depth-and-crease ink lines. `towers.gd` holds five towers that replace the oak trestle: keep, cask, tripod, carousel, folly.

## Broadcast noon

Television anime: two hard tones, violet shadows, thin lines in each part's own darkened colour, patched turf, hard cumulus. Lanky grinners, a heroic knight, stone keeps.

## The funnies

A Saturday-morning cartoon: flat candy colour, plain darkened shadows, a fat even black hull line, banded sky, scalloped hills, daisies. Squat grinners, a chibi knight, casks on legs.

## Pulp

A comic page at sundown: three tones ending in solid black, an orange rim on the dark side, ink lines of varying weight, a dotted sky in red bands. Brutes, a broad knight, iron tripods.

## Blue hour

Painterly cel without lines: three soft tones, blue shade, a moonlit rim, bloom on lanterns and elixir, a graded sky with stars. Slight grinners, a slender knight, clockwork carousels.

## Open

Everything shades for one directional light; lantern and blast light is faked with unlit colour and bloom. Costs are estimates, not measured at the cap. The figures are the paper and ink kit's blockouts under new proportions; only the towers are new shapes.
