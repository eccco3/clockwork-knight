# Rebuilds the git-ignored models (assets/models/*.glb) from source, imports them into Godot and bakes the hall's
# lightmap (assets/lightmaps/). The bake runs the Godot editor on a hidden desktop for a few minutes.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$blender = Join-Path $root 'toolchain\blender\blender.exe'
$python = Join-Path $root 'toolchain\blender\4.5\python\bin\python.exe'
$godot = Join-Path $root 'toolchain\godot\Godot_v4.7.2-stable_win64_console.exe'

function Invoke-Step([string]$name, [string]$exe, [string[]]$arguments) {
  $started = Get-Date
  $ErrorActionPreference = 'Continue' # Godot prints harmless errors on exit; only the exit code counts
  & $exe @arguments | Out-Host
  if ($LASTEXITCODE -ne 0) { throw "$name failed with exit code $LASTEXITCODE" }
  '{0,-8} {1,5:N0} s' -f $name, ((Get-Date) - $started).TotalSeconds
}

Push-Location $root
try {
  Invoke-Step 'hall' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/build_hall.py')
  Invoke-Step 'knight' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/knight/build_knight.py',
    '--', '--out', 'assets/models/knight.glb')
  Invoke-Step 'grinner' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/grinner/build_grinner.py',
    '--', '--out', 'assets/models/grinner.glb')
  Invoke-Step 'scuttler' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/grinner/build_grinner.py',
    '--', '--kind', 'scuttler', '--out', 'assets/models/scuttler.glb')
  Invoke-Step 'folio' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_grinner.py',
    '--', '--out', 'assets/models/folio_grinner.glb')
  Invoke-Step 'f-scuttler' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_grinner.py',
    '--', '--kind', 'scuttler', '--out', 'assets/models/folio_scuttler.glb')
  Invoke-Step 'snake' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_snake.py',
    '--', '--out', 'assets/models/folio_snake.glb')
  Invoke-Step 'tower' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/tower/build_tower.py',
    '--', '--out', 'assets/models/arrow_tower.glb')
  Invoke-Step 'lobber' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/tower/build_tower.py',
    '--', '--kind', 'lobber', '--out', 'assets/models/lobber_tower.glb')
  Invoke-Step 'f-tower' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_tower.py',
    '--', '--out', 'assets/models/folio_arrow_tower.glb')
  Invoke-Step 'f-lobber' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_tower.py',
    '--', '--kind', 'lobber', '--out', 'assets/models/folio_lobber_tower.glb')
  Invoke-Step 'grove' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_grove.py',
    '--', '--out', 'assets/models/folio_grove.glb')
  Invoke-Step 'vein' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_vein.py',
    '--', '--out', 'assets/models/folio_vein.glb')
  Invoke-Step 'jack' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_worker.py',
    '--', '--out', 'assets/models/folio_lumberjack.glb')
  Invoke-Step 'miner' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_worker.py',
    '--', '--kind', 'miner', '--out', 'assets/models/folio_miner.glb')
  Invoke-Step 'core' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_core.py',
    '--', '--out', 'assets/models/folio_core.glb')
  Invoke-Step 'chest' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_chest.py',
    '--', '--out', 'assets/models/folio_chest.glb')
  Invoke-Step 'pit' $blender @('--background', '--python-exit-code', '1', '--python', 'tools/folio/build_pit.py',
    '--', '--out', 'assets/models/folio_pit.glb')
  foreach ($model in 'hall', 'knight', 'grinner', 'scuttler', 'folio_grinner', 'folio_scuttler', 'folio_snake', 'arrow_tower',
    'lobber_tower', 'folio_arrow_tower', 'folio_lobber_tower', 'folio_grove', 'folio_vein',
    'folio_lumberjack', 'folio_miner', 'folio_core', 'folio_chest', 'folio_pit') {
    if (-not (Test-Path "assets\models\$model.glb")) { throw "$model.glb was not written" }
  }
  Invoke-Step 'import' $godot @('--path', '.', '--headless', '--import')
  Invoke-Step 'lightmap' $python @('-I', 'dev/quiet.py', '--path', '.', '--editor', 'res://scenes/hall.tscn', '--', 'bake-lightmaps')
  if (-not (Test-Path 'assets\lightmaps\hall.exr')) { throw 'the hall lightmap was not written' }
} finally {
  Pop-Location
}
