# The project's checks: the documentation rules, a headless Godot import and a short siege on a hidden desktop.
# Exits 1 and names the failing check if any fails, printing the errors Godot reported.
#   powershell -NoProfile -File tools\check.ps1
$ErrorActionPreference = 'Continue'
$root = (git -C $PSScriptRoot rev-parse --show-toplevel).Trim()
Set-Location $root

$SiegeEvents = '1:call:wake;1:press:move_forward;6:call:towers;12:quit'
$GodotErrors = 'SCRIPT ERROR|Parse Error|^ERROR:|Failed to load|Cannot call method|Invalid (access|call|get|set)'

function Find-Upward([string] $relative) {
	for ($dir = Get-Item $root; $dir; $dir = $dir.Parent) {
		$path = Join-Path $dir.FullName $relative
		if (Test-Path $path) { return $path }
	}
	throw "$relative not found above $root"
}

$python = Find-Upward 'toolchain\blender\4.5\python\bin\python.exe'
$sh = (Get-Command sh -ErrorAction SilentlyContinue).Source
if (-not $sh) { $sh = Join-Path $env:ProgramFiles 'Git\bin\sh.exe' }

$failed = @()

function Invoke-Check([string] $name, [scriptblock] $run) {
	$started = Get-Date
	$output = & $run 2>&1 | ForEach-Object { "$_" }
	$code = $LASTEXITCODE
	$errors = @($output | Select-String -Pattern $GodotErrors | ForEach-Object Line)
	$seconds = [int]((Get-Date) - $started).TotalSeconds
	if ($code -ne 0 -or $errors) {
		Write-Output "FAIL $name (exit $code, $seconds s)"
		if ($errors) { $errors | Select-Object -First 40 } else { $output | Select-Object -Last 40 }
		$script:failed += $name
	} else {
		Write-Output "ok   $name ($seconds s)"
	}
}

Invoke-Check 'docs' { & $sh tools/check_docs.sh }
Invoke-Check 'import' { & $python -I dev\quiet.py --path . --headless --import }
Invoke-Check 'siege' {
	& $python -I dev\quiet.py --path . res://dev/drive.tscn --fixed-fps 60 --resolution 640x360 -- `
		scene=res://dev/siege.tscn "do=$SiegeEvents"
}

if ($failed) { Write-Output "Checks failed: $($failed -join ', ')"; exit 1 }
Write-Output 'All checks passed.'
