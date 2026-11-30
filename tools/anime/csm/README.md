# Chainsaw Man take: builds

Builds the figures of dev/styles/anime/csm into its gitignored `models/`, beside the import settings kept there.
After cloning, from the checkout, then `godot --headless --import`:

```
tools\anime\csm\run.ps1 -Limit 300 -Blender --python tools\anime\csm\build_knight.py
tools\anime\csm\run.ps1 -Limit 300 -Blender --python tools\anime\csm\build_grinner.py
tools\anime\csm\run.ps1 -Limit 300 -Blender --python tools\anime\csm\build_tower.py :: --kind arrow
tools\anime\csm\run.ps1 -Limit 300 -Blender --python tools\anime\csm\build_tower.py :: --kind lobber
```

The knight takes 20 seconds and needs `assets/models/knight.glb`; the grinner 40, the towers 15 each. `:: --shots
<dir>` adds flat-lit previews. `kit.py` makes the pieces, `paint.py` their paint charts; run.ps1's
header says how it runs Godot hidden and records clips.
