# Draughted sketch

One take on the siege, `folio.gd`, in the manner of Blue Prince's rendering (Dogubomb, 2025), on `../cel/stage.gd` and its shaders. `tools\styles\cel.ps1` photographs it into `dev/shots/styles/draughted/` and lays out `sheet.png`.

## What defines that look

From reviews, interviews and its art director's talk listing: a cel-shaded 3D world that reads as storybook or graphic-novel illustration; bold, sketchy, deliberately imperfect dark lines; flat colour with drawn rather than computed shading; a floorplan and draughting motif; all of it from one shader and four textures. From memory of its screenshots, unverified here: muted colour keyed to deep blue, even light with soft shadows, pen hatching in the shade.

## What the sketch takes from it

Flat, slightly muted colour keyed to one blue; a single soft shadow tone; ink outlines on silhouettes and creases whose weight swells and thins by noise read at the surface; loose hatching in the shade laid in each part's UV. Only the rendering is borrowed: the scene, figures and half-timbered folly towers are ours.

## To build

Meshes with deliberate hard edges; UVs laid so hatching follows form, or hand-drawn hatch textures; one material; a depth-and-normal line pass, about 0.3 ms at 1080p by estimate.

## Open

Hatching and line weight are anchored to surfaces, so they should hold in motion, but no motion was rendered. Lines one pixel wide on distant figures may shimmer. Shades for one directional light only.
