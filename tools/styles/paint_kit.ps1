# Renders the hand-painted, impasto and faceted style sketches (dev/styles/paint_kit) hidden and lays out their contact sheets:
#   tools\styles\paint_kit.ps1 [-Take <id or style>[,...]] [-Views wide,grinner,knight,blast] [-Sheets] [-Check]
# -Check only parses the scripts. A run that outlasts -Limit seconds is killed, so a script error cannot leave
# Godot running. Works from a worktree: the toolchain is found in a parent folder.
param([string]$Take = "", [string]$Views = "", [switch]$Sheets, [switch]$Check, [int]$Limit = 240)

$root = Split-Path (Split-Path $PSScriptRoot)
$python = $null
for ($dir = $root; $dir; $dir = Split-Path $dir) {
    $try = Join-Path $dir "toolchain\blender\4.5\python\bin\python.exe"
    if (Test-Path $try) { $python = $try; break }
}
if (-not $python) { throw "toolchain not found" }

function Invoke-Quiet([string[]]$Arguments) {
    $log = [IO.Path]::GetTempFileName()
    $all = @("-I", (Join-Path $root "dev\quiet.py"), "--path", $root) + $Arguments
    $quoted = $all | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }
    $run = Start-Process -FilePath $python -ArgumentList $quoted -NoNewWindow -PassThru `
        -RedirectStandardOutput $log -RedirectStandardError "$log.err"
    if (-not $run.WaitForExit($Limit * 1000)) {
        & taskkill /PID $run.Id /T /F | Out-Null
        "sketch: killed after $Limit s"
    }
    Get-Content $log, "$log.err" | Where-Object { $_ -match 'sketch:|sheet:|ERROR|error|Error|at:' }
    Remove-Item $log, "$log.err"
}

if ($Check) {
    foreach ($script in Get-ChildItem (Join-Path $root "dev\styles\paint_kit\*.gd")) {
        Invoke-Quiet @("--headless", "--check-only", "--script", "res://dev/styles/paint_kit/$($script.Name)")
    }
    return
}
if (-not $Sheets -or $Take -or $Views) {
    $user = @()
    if ($Take) { $user += "take=$Take" }
    if ($Views) { $user += "views=$Views" }
    Invoke-Quiet (@("res://dev/styles/paint_kit/sketch.tscn", "--resolution", "320x180", "--") + $user)
}
if ($Sheets) {
    Invoke-Quiet @("res://dev/styles/paint_kit/sheet.tscn", "--resolution", "320x180")
}
