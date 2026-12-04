The dev's development rules are in `DEV.md`.
The dev's game design is in `DESIGN.md`.

## Tools

`.gdignore` hides third-party `toolchain/` from Godot.

- Godot 4.7.2: `toolchain\godot\Godot_v4.7.2-stable_win64_console.exe`
- Blender 4.5.16: `toolchain\blender\blender.exe`
- Both are Windows-native: use PowerShell.
- System `python` is a hanging Store stub: use `toolchain\blender\4.5\python\bin\python.exe -I`.

## Build and run

- All models, the Godot import and the lightmap: `tools\build_models.ps1`. Needed after cloning.
- Lightmap alone: `godot --editor --path . res://scenes/hall.tscn -- bake-lightmaps` takes fourteen minutes; `draft` two. Rebake after rebuilding.
- Materials, then scene: `godot --headless --path . --script res://builders/hall_materials.gd`, then `hall_scene.gd`.
- Knight: `blender --background --python tools/knight/build_knight.py -- --out assets/models/knight.glb` (80 s), then `godot --path . --headless --import`. `--seat culet|armour` replaces her tabard.
- Grinner: `blender --background --python tools/grinner/build_grinner.py -- --out assets/models/grinner.glb` (seven minutes), then import; `--kind scuttler` for `scuttler.glb`. `--shots dir` adds turnarounds; `--clay a.png` alone previews the bare mesh.
- A style's own figures: `tools/<style>/build_*.py`, each run by `build_models.ps1`.
- Towers (`tools/tower/build_tower.py`, `--kind lobber`): likewise (fifteen seconds), dressed by `*_tower.gd`; `--detail 0.5` halves a tower's triangles.
- Never combine `--only` with `--out`: it overwrites the full model.
- Run: `godot --path .`. Playtest picker to pin: `tools\playtest\install.ps1` in the main checkout; `playtest.ps1 -DryRun` tests it.
- Scripted play: `dev/drive.tscn` with `--fixed-fps 60`; `dev/shot.tscn` photographs a scene; headers list arguments.
- Never open Godot windows on the dev's screen unless he is playtesting: replace `godot` with `toolchain\blender\4.5\python\bin\python.exe -I dev\quiet.py`; `--timing` first times the GPU alone.
- Clips: `tools\clip.py out.mp4 <drive arguments>` (that Python) records `dev/drive.tscn` hidden.
- Capped at 60 fps. Frame times: `dev/drive.tscn` perf events; siege, `BUDGET`, `call:tally`: `dev/siege.gd`.

## Where things are

- The playtest picker shows `metadata/playable` scenes and `metadata/dev_tool` tools. `scenes/main.tscn` is the hall.
- `project.godot` holds the input map and layer names, which `scripts/layers.gd` gives code.
- The `App` autoload, `scripts/app.gd`: keys Esc, F11, H, cursor capture, playable scenes' controls hint; `metadata/t_does` renames its T.
- `scripts/outdoors.gd` builds the siege's ground, grass and light.
- `dev/` tests the game; `builders/` builds in Godot; `tools/`, hidden from Godot, builds and fetches assets.
- `scripts/`: player controller, animator, camera rig; `looks.gd` makes figures' wood, metal and eye materials; fighters carry `Health`, `Hurtbox`, `Strike`.
- `scripts/style.gd`: the game's look, Folio (`styles/folio.gd`), replaces what it overrides.
- Lamps are baked; only the fire is live. `scripts/hall.gd` makes those marked `lights_characters` light the Characters layer only, and `shadows_characters` cancelling pairs that leave character shadows on the baked floor.
- `addons/lightmap_bake` presses the editor's bake button.
- `tools/sculpt/` is the characters' shared toolkit.
- `tools/knight/` builds the knight, `assets/textures/knight/face_paint.png` and its placement `face_paint.json`; `tools/build_hall.py` and `builders/hall_*.gd` build the hall, which Folio repaints from the bake in `styles/folio/hall.gd`.
- Only stand-ins such as `KnightShadow` (`tools/knight/shadow.py`) cast figures' shadows.
- `tools/grinner/` builds the grinner and four-legged scuttler, `tools/folio/` Folio's and the snake; `import_grinner.gd` adds their AnimationTree; `scripts/enemy.gd` moves them, extended by `grinner.gd`, `snake.gd`. `dev/stage.tscn` stands models, `dev/waddler.tscn`, `scuttler.tscn`, `snake.tscn` moving.
- `tools/sculpt/levels.gd` chains detail levels, proven by `dev/detail_check.gd -- <model>`.
- Towers: `scripts/tower.gd`, `tower_site.gd`, `scenes/*_tower.tscn`; Folio's: `tools/folio/belvedere.py`, `derrick.py`; `arrows.gd`, `bombs.gd`, `blasts.gd` draw missiles.
- Resource nodes, `scripts/resource_node.gd`: lumber, `lumber_node.gd`, `lumberyard.gd`; metal, `metal_node.gd`, `mine.gd`; workers, `worker.gd`; `build_menu.gd`, charging `stock.gd`'s prices; `tools/folio/build_grove.py`, `build_vein.py`, `build_worker.py`.
- Camps, `scripts/camp.gd`, guard a chest, `chest.gd`, `tools/folio/chest.py`; pits, `grinner_pit.gd`, `tools/folio/pit.py`; `dev/siege.gd` places them, nodes, sites, core: `clockwork_core.gd`, `tools/folio/core.py`, `core_works.py`, `dev/core_check.tscn`.

## Repository

- `tools/check_docs.sh` enforces `DEV.md`'s four documentation rules; `tools/hooks/pre-commit` runs it. After cloning: `git config core.hooksPath tools/hooks`.
- First-party means everything git tracks except `tools/downloads/`.
- Git ignores `toolchain/`, `.godot/`, `dev/shots/` and what `tools/fetch_assets.ps1` and `build_models.ps1` restore.
- Commit with Windows git, not WSL.

## Downloads

CC0: Quaternius Universal Animation Library 1 and 2 (hand-keyed, not mocap); Poly Haven scans and sky.
