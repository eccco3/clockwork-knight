# Runs one job of the Chainsaw Man take under a time limit and prints its output lines matching -Filter:
#   tools\anime\csm\run.ps1 [-Limit 180] [-Filter regex] <godot arguments>      Godot hidden, through dev\quiet.py
#   tools\anime\csm\run.ps1 -Timing <godot arguments>                           the same, alone on the GPU
#   tools\anime\csm\run.ps1 -Blender --python tools\anime\csm\build.py -- ...   Blender in the background
#   tools\anime\csm\run.ps1 -Clip out.mp4 <clip.py arguments>                   tools\clip.py
# Write :: for a bare -- . A job that outlasts -Limit seconds is killed with its children. Works from a worktree:
# the toolchain is found in a parent folder.
param([int]$Limit = 180, [string]$Filter = '.', [switch]$Blender, [switch]$Timing, [switch]$Clip,
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$Rest)

$root = Split-Path (Split-Path (Split-Path $PSScriptRoot))
$tools = $null
for ($dir = $root; $dir; $dir = Split-Path $dir) {
    if (Test-Path (Join-Path $dir "toolchain\blender\blender.exe")) { $tools = Join-Path $dir "toolchain"; break }
}
if (-not $tools) { throw "toolchain not found" }
$python = Join-Path $tools "blender\4.5\python\bin\python.exe"
$Rest = @($Rest | ForEach-Object { if ($_ -eq '::') { '--' } else { $_ } })
if ($Blender) {
    $exe = Join-Path $tools "blender\blender.exe"
    $all = @("--background", "--factory-startup", "--python-exit-code", "1") + $Rest
} elseif ($Clip) {
    $exe = $python
    $all = @("-I", (Join-Path $root "tools\clip.py")) + $Rest
} else {
    $exe = $python
    $all = @("-I", (Join-Path $root "dev\quiet.py"))
    if ($Timing) { $all += "--timing" }
    $all += @("--path", $root) + $Rest
}
$log = [IO.Path]::GetTempFileName()
$quoted = $all | ForEach-Object { if ($_ -match '[\s;]') { '"' + $_ + '"' } else { $_ } }
$run = Start-Process -FilePath $exe -ArgumentList $quoted -NoNewWindow -PassThru -WorkingDirectory $root `
    -RedirectStandardOutput $log -RedirectStandardError "$log.err"
if (-not $run.WaitForExit($Limit * 1000)) {
    & taskkill /PID $run.Id /T /F | Out-Null
    "run: killed after $Limit s"
}
Get-Content $log, "$log.err" | Where-Object { $_ -match $Filter } | Select-Object -Last 200
Remove-Item $log, "$log.err"
