# Jujutsu Kaisen sketch

The siege after the look of MAPPA's Jujutsu Kaisen (2020, 2023): only the look. Figures, towers and land are ours.

## What defines the look

Night in deep indigo with hard cyan and red edge light, as in the second season's Shibuya; hard two-tone cel shade under heavy black line; cursed energy as violet fire in flat, ink-edged shapes round a white core; smoke and debris as flat outlined tones; impact frames, the picture cut to black and white, swapped, crimson along every edge and black lightning cracking out; wide, low, tilted and overhead lenses with hard shakes; animation on twos; painted backgrounds; lesser curses grotesque, many-eyed and toothed, crumbling to black ash when exorcised.

## What is here

- `jjk.gd`: the Style, not in `res://styles`. `siege.tscn` takes it up and directs the camera (`call:shot:<name>`, listed in `siege.gd`).
- `models/`, git-ignored: built by `tools/anime/jjk/build.py` on the realistic rigs and clips. The knight is still a wooden doll in red-brown lacquer and brass; the grinner is six-eyed, with a mouth in its belly; the towers stand on vermilion posts under tiled roofs.
- `figure.gdshader` and `hull.gdshader`: cel paint and ink line, lit from two fixed directions, so tones hold on moving figures.
- `ground`, `grass`, `sky`: a painted night over the realistic scans, with cedars beyond the walls.
- `blast`, `orb`: cursed-energy blasts on twos. `finish`: lens split, grade, vignette and impact frames.
- `stand.tscn`: models against a flat night, under `dev/shot.tscn`.

## Build and run

    blender --background --python tools/anime/jjk/build.py -- --kind grinner|knight|arrow_tower|lobber_tower
    godot --path . --headless --import
    godot --path . res://dev/styles/anime/jjk/siege.tscn
