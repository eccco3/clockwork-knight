# Renders the cel and draughted style sketches (dev/styles/cel, dev/styles/draughted) hidden, then their contact sheets:
#   tools\styles\cel.ps1 [-Take cel/noon[,...]] [-Views wide,grinner,knight,towers,blast] [-NoSheets] [-OnlySheets]
# A run that outlasts -Limit seconds is killed, so a script error cannot leave Godot running. Works from a
# worktree: the toolchain is found in a parent folder.
param([string[]]$Take = @(), [string]$Views = "", [switch]$NoSheets, [switch]$OnlySheets, [int]$Limit = 180)

$groups = [ordered]@{ cel = "noon", "funnies", "pulp", "blue_hour"; draughted = "folio" }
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
        "cel: killed after $Limit s"
    }
    Get-Content $log, "$log.err" | Where-Object { $_ -match 'shot:|sheet:|triangles|ERROR|error|Error|at:' }
    Remove-Item $log, "$log.err"
}

if (-not $Take) { $Take = $groups.Keys | ForEach-Object { $g = $_; $groups[$g] | ForEach-Object { "$g/$_" } } }
foreach ($one in $(if ($OnlySheets) { @() } else { $Take })) {
    $user = @("take=$one")
    if ($Views) { $user += "views=$Views" }
    Invoke-Quiet (@("res://dev/styles/paper_ink_kit/sketch.tscn", "--resolution", "1920x1080", "--") + $user)
}
if (-not $NoSheets) {
    foreach ($g in $groups.Keys) {
        Invoke-Quiet @("res://dev/styles/cel/sheet.tscn", "--resolution", "320x180", "--", "style=$g",
            "takes=$($groups[$g] -join ',')")
    }
}
