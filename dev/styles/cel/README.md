# Cel sketches

The pulp cel take on the siege, a `<take>.gd` on `stage.gd`, which extends `../paper_ink_kit/stage.gd`. `tools\styles\cel.ps1` photographs them (and `../draughted`, `../anime`) hidden through `../paper_ink_kit/sketch.tscn take=cel/<take>` into `dev/shots/styles/cel/`, then lays out `sheet.png` with `sheet.tscn`, which prints each take's `TITLE`, `IDEA` and `BUILD`, wrapped.

`cel.gdshader` cuts one directional light into flat tones, with tinted shade, a rim and surface-anchored hatching. `hull.gdshader` draws outlines as inverted hulls, built by `stage.gd`'s `hull_of`. `finish.gdshader` is the screen pass: sky by view direction, air, depth-and-crease ink lines, then grade, vignette and grain. `towers.gd` holds five towers that replace the oak trestle: keep, cask, tripod, carousel, folly; `figures` also takes a take's own tower builder.

## Pulp

A comic page at sundown: three tones ending in solid black, an orange rim on the dark side, ink lines of varying weight, a dotted sky in red bands. Brutes, a broad knight, iron tripods.

## Open

Everything shades for one directional light; lantern and blast light is faked with unlit colour and bloom. Costs are estimates, not measured at the cap. The figures are the paper and ink kit's blockouts under new proportions; only the towers are new shapes.
