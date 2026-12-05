# Has a Claude Code agent (Opus, medium effort) review this branch's change against -Base for code quality, using
# the checklist in tools/review.prompt, and fix what it finds in the change or the code round it. The script then runs
# tools/check.ps1 itself and commits the fixes, with the agent's report as the message.
#   powershell -NoProfile -File tools\review.ps1 [-Base main]
# It uses the Windows claude CLI if it is logged in, else the one in WSL, reaching Windows git and PowerShell from
# there. The agent's session is kept: `claude --resume <session>` from this checkout, on that side, reopens it.
param([string] $Base = 'main')
$ErrorActionPreference = 'Continue'
$root = (git -C $PSScriptRoot rev-parse --show-toplevel).Trim()
Set-Location $root

$Model = 'opus'
$Effort = 'medium'
$Distro = 'Ubuntu-24.04'
$Trailer = 'Co-Authored-By: Claude Opus <noreply@anthropic.com>'
$GitReads = 'diff', 'log', 'show', 'status', 'blame', 'grep', 'ls-files'

function Stop-Review([string] $why) { Write-Output "review: $why"; exit 1 }

function Test-LoggedIn([string[]] $claude) {
	$exe, $rest = $claude
	try { return (& $exe @rest auth status 2>$null | Out-String | ConvertFrom-Json).loggedIn } catch { return $false }
}

# How to start claude, and the commands the agent runs for git and the checks from where it runs.
function Find-Claude {
	$windows = (Get-Command claude -ErrorAction SilentlyContinue).Source
	if (-not $windows) {
		$windows = Get-ChildItem "$env:LOCALAPPDATA\Claude-Data\*\claude-code\*\*\claude.exe" -ErrorAction SilentlyContinue |
			Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName
	}
	if ($windows -and (Test-LoggedIn @($windows))) {
		return @{ Command = @($windows); Git = 'git'; PowerShell = 'powershell' }
	}
	$wsl = @('wsl.exe', '-d', $Distro, '--cd', $root, '--exec', 'claude')
	if (Test-LoggedIn $wsl) { return @{ Command = $wsl; Git = 'git.exe'; PowerShell = 'powershell.exe' } }
	Stop-Review "no logged-in claude CLI on Windows or in WSL's ${Distro}: run ``claude auth login`` on either"
}

if (git status --porcelain) { Stop-Review 'commit or set aside uncommitted work first: the review commits its fixes' }
git rev-parse --verify --quiet $Base > $null
if ($LASTEXITCODE -ne 0) { Stop-Review "no branch $Base" }
if (-not (git log --oneline "$Base..HEAD")) { Stop-Review "HEAD has no commits beyond $Base" }

$claude = Find-Claude
$check = "$($claude.PowerShell) -NoProfile -File tools/check.ps1"
$allowed = @($GitReads | ForEach-Object { "Bash($($claude.Git) $_*)" }) + "Bash($check)"
$prompt = (Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot 'review.prompt'))
$prompt = $prompt.Replace('{base}', $Base).Replace('{git}', $claude.Git).Replace('{check}', $check)
Write-Output "review: $Model at $Effort effort on $(git rev-parse --short HEAD) against $Base, by $($claude.Command -join ' ')"

$OutputEncoding = [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$exe, $rest = $claude.Command
$started = Get-Date
$json = $prompt | & $exe @rest -p --model $Model --effort $Effort --output-format json `
	--permission-mode acceptEdits --tools 'Read,Edit,Write,Glob,Grep,Bash' `
	--allowedTools @allowed | Out-String
$minutes = [math]::Round(((Get-Date) - $started).TotalMinutes, 1)
try { $run = $json | ConvertFrom-Json } catch { $run = $null }
if (-not $run) { Stop-Review "the agent gave no result:`n$json" }
if ($run.is_error) {
	Stop-Review "the agent failed: $($run.result)`nIf it is a login, run ``$($claude.Command -join ' ') auth login``."
}

$report = $run.result.Trim()
$tokens = $run.usage.input_tokens + $run.usage.cache_creation_input_tokens + $run.usage.cache_read_input_tokens +
	$run.usage.output_tokens
Write-Output $report
Write-Output ("review: {0} min, {1} turns, {2:N0} tokens, `${3:N2}, session {4}" -f
	$minutes, $run.num_turns, $tokens, $run.total_cost_usd, $run.session_id)

if (-not (git status --porcelain)) { Write-Output 'review: no changes'; exit 0 }
powershell -NoProfile -File (Join-Path $PSScriptRoot 'check.ps1')
if ($LASTEXITCODE -ne 0) { Stop-Review 'the fixes fail the checks; they are left uncommitted' }

$subject, $body = $report -split "`r?`n", 2
$message = Join-Path ([IO.Path]::GetTempPath()) "review-$PID.txt"
[IO.File]::WriteAllText($message, "Code review: $subject`n`n$("$body".Trim())`n`n$Trailer`n",
	(New-Object System.Text.UTF8Encoding $false))
git add -A
git commit -q -F $message
Remove-Item $message
Write-Output "review: committed $(git rev-parse --short HEAD)"
