# Downloads the third-party files this project builds from: Poly Haven's CC0 surface scans and sky HDRI.
# Re-runnable: skips files that already exist.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$root = Split-Path -Parent $PSScriptRoot
$ua = @{ 'User-Agent' = 'scene-builder/1.0' }
$res = '2k'

$textures = @(
  # hall (builders/hall_materials.gd): stone and plaster
  'painted_plaster_wall','white_rough_plaster','rock_surface','rough_concrete',
  # hall: timber and furniture
  'fine_grained_wood','oak_veneer_01','dark_wood','rough_wood','wood_cabinet_worn_long','wood_table_worn',
  'planks_brown_10','bark_brown_02',
  # hall: soft goods and props
  'brown_leather','floral_jacquard','rough_linen','wool_boucle','hessian_230','rusty_metal_02',
  # outdoors: bare earth and its mossy patches
  'brown_mud_02','forrest_ground_01'
)
$maps = [ordered]@{ Diffuse = 'albedo'; nor_gl = 'normal'; arm = 'arm'; Displacement = 'height' }

foreach ($id in $textures) {
  $dir = Join-Path $root "assets\textures\$id"
  New-Item -ItemType Directory -Force $dir | Out-Null
  $files = $null
  foreach ($m in $maps.Keys) {
    $out = Join-Path $dir "$($maps[$m]).jpg"
    if (Test-Path $out) { continue }
    if ($null -eq $files) { $files = Invoke-RestMethod -Uri "https://api.polyhaven.com/files/$id" -Headers $ua }
    $entry = $files.$m
    if ($null -eq $entry -or $null -eq $entry.$res -or $null -eq $entry.$res.jpg) { continue }
    Invoke-WebRequest -Uri $entry.$res.jpg.url -OutFile $out -Headers $ua
  }
  "{0,-28} {1}" -f $id, ((Get-ChildItem $dir -File | ForEach-Object { $_.Name }) -join ' ')
}

$hdris = @('kloppenheim_06_puresky')
$hdir = Join-Path $root 'assets\hdri'
New-Item -ItemType Directory -Force $hdir | Out-Null
foreach ($id in $hdris) {
  $out = Join-Path $hdir "$id.hdr"
  if (-not (Test-Path $out)) {
    $files = Invoke-RestMethod -Uri "https://api.polyhaven.com/files/$id" -Headers $ua
    Invoke-WebRequest -Uri $files.hdri.$res.hdr.url -OutFile $out -Headers $ua
  }
  "{0,-28} {1:N1} MB" -f $id, ((Get-Item $out).Length / 1MB)
}

