# Has a Claude Code agent (Opus, medium effort) review this branch's change against -Base for code quality, using
# the checklist in tools/review.prompt, and fix what it finds in the change or the code round it. The script then runs
# tools/check.ps1 itself and commits the fixes, with the agent's report as the message.
#   powershell -NoProfile -File tools\review.ps1 [-Base main]
# The agent's session is kept: `claude --resume <session>` from this checkout reopens it.
param([string] $Base = 'main')
$ErrorActionPreference = 'Continue'
$root = (git -C $PSScriptRoot rev-parse --show-toplevel).Trim()
Set-Location $root

$Model = 'opus'
$Effort = 'medium'
$Trailer = 'Co-Authored-By: Claude Opus <noreply@anthropic.com>'
$AllowedTools = @(
	'Bash(git diff *)', 'Bash(git log *)', 'Bash(git show *)', 'Bash(git status*)', 'Bash(git blame *)',
	'Bash(git grep *)', 'Bash(git ls-files*)',
	'Bash(powershell -NoProfile -File tools/check.ps1)', 'Bash(powershell -NoProfile -File tools\check.ps1)'
)

function Stop-Review([string] $why) { Write-Output "review: $why"; exit 1 }

function Find-Claude {
	$onPath = Get-Command claude -ErrorAction SilentlyContinue
	if ($onPath) { return $onPath.Source }
	$bundled = Get-ChildItem "$env:LOCALAPPDATA\Claude-Data\*\claude-code\*\*\claude.exe" -ErrorAction SilentlyContinue |
		Sort-Object LastWriteTime -Descending | Select-Object -First 1
	if ($bundled) { return $bundled.FullName }
	Stop-Review 'no claude CLI on PATH or in the Claude desktop app''s data folder'
}

if (git status --porcelain) { Stop-Review 'commit or set aside uncommitted work first: the review commits its fixes' }
git rev-parse --verify --quiet $Base > $null
if ($LASTEXITCODE -ne 0) { Stop-Review "no branch $Base" }
if (-not (git log --oneline "$Base..HEAD")) { Stop-Review "HEAD has no commits beyond $Base" }

$prompt = (Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot 'review.prompt')).Replace('{base}', $Base)
$claude = Find-Claude
Write-Output "review: $Model at $Effort effort on $(git rev-parse --short HEAD) against $Base, by $claude"

$OutputEncoding = [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$started = Get-Date
$json = $prompt | & $claude -p --model $Model --effort $Effort --output-format json `
	--permission-mode acceptEdits --permission-prompts none --tools 'Read,Edit,Write,Glob,Grep,Bash' `
	--allowedTools $AllowedTools | Out-String
$minutes = [math]::Round(((Get-Date) - $started).TotalMinutes, 1)
try { $run = $json | ConvertFrom-Json } catch { Stop-Review "the agent's output was not JSON:`n$json" }
if ($run.is_error) { Stop-Review "the agent failed: $($run.result)" }

$report = $run.result.Trim()
$tokens = $run.usage.input_tokens + $run.usage.cache_creation_input_tokens + $run.usage.cache_read_input_tokens +
	$run.usage.output_tokens
Write-Output $report
Write-Output ("review: {0} min, {1} turns, {2:N0} tokens, `${3:N2}, session {4}" -f
	$minutes, $run.num_turns, $tokens, $run.total_cost_usd, $run.session_id)

if (-not (git status --porcelain)) { Write-Output 'review: no changes'; exit 0 }
powershell -NoProfile -File (Join-Path $PSScriptRoot 'check.ps1')
if ($LASTEXITCODE -ne 0) { Stop-Review 'the fixes fail the checks; they are left uncommitted' }

$subject = ($report -split "`r?`n" | Where-Object { $_.Trim() } | Select-Object -First 1).Trim()
$message = Join-Path ([IO.Path]::GetTempPath()) "review-$PID.txt"
[IO.File]::WriteAllText($message, "Code review: $subject`n`n$report`n`n$Trailer`n", (New-Object System.Text.UTF8Encoding $false))
git add -A
git commit -q -F $message
Remove-Item $message
Write-Output "review: committed $(git rev-parse --short HEAD)"
