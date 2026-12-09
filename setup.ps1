# Blox Shorts (Blender) - one-time setup for Windows.
# Run from this folder:  powershell -ExecutionPolicy Bypass -File .\setup.ps1
# Add -Test to render the 10-second test video at the end.
param([switch]$Test, [switch]$NoSkill)

$ErrorActionPreference = 'Stop'
$Root     = $PSScriptRoot
$Kit      = Join-Path $Root 'blox-studio'
$Upstream = 'https://github.com/BetaVersionHQ/beta-version-blox-studio'
$Commit   = '7142ea3a5b8daee3df8248a491de429b4decbf12'   # the version patches/blox-shorts.patch was made for

function Say($m)  { Write-Host "`n== $m" -ForegroundColor Cyan }
function Have($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function Need($cmd, $wingetId, $label) {
    if (Have $cmd) { Write-Host "ok  $label"; return }
    Write-Host "missing  $label - installing with winget ($wingetId)" -ForegroundColor Yellow
    winget install --id $wingetId -e --accept-source-agreements --accept-package-agreements
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
    if (-not (Have $cmd)) { throw "$label installed but not on PATH yet. Close this window, open a new one and run setup.ps1 again." }
}

Say '1/7 Tools'
Need git    'Git.Git'      'Git'
Need ffmpeg 'Gyan.FFmpeg'  'ffmpeg'
Need uv     'astral-sh.uv' 'uv (installs the right Python for the voice)'

$Blender = $env:BLENDER
if (-not $Blender) {
    $Blender = Get-ChildItem 'C:\Program Files\Blender Foundation\*\blender.exe' -ErrorAction SilentlyContinue |
               Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $Blender) {
    Write-Host 'missing  Blender - installing with winget' -ForegroundColor Yellow
    winget install --id BlenderFoundation.Blender -e --accept-source-agreements --accept-package-agreements
    $Blender = Get-ChildItem 'C:\Program Files\Blender Foundation\*\blender.exe' |
               Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $Blender) { throw 'Blender not found. Install Blender 5.2 or newer, then set $env:BLENDER to blender.exe and run again.' }
Write-Host "ok  Blender: $Blender"

Say '2/7 Download the Blox Studio kit (MIT, by Beta Version)'
if (-not (Test-Path $Kit)) {
    git clone $Upstream $Kit
}
git -C $Kit fetch --quiet origin
$dirty = git -C $Kit status --porcelain --untracked-files=no
if ($dirty) { Write-Host 'kit already patched (local changes found) - skipping checkout and patch' }
else {
    git -C $Kit checkout --quiet $Commit
    Say '3/7 Add the Blox Shorts changes (cast looks, dances, blackout, dive camera, branding switch)'
    git -C $Kit apply --whitespace=nowarn (Join-Path $Root 'patches\blox-shorts.patch')
    Write-Host 'ok  patch applied'
}

Say '4/7 Copy the cast and the example projects'
Copy-Item (Join-Path $Root 'kit-extras\cast') (Join-Path $Kit 'kit') -Recurse -Force
Copy-Item (Join-Path $Root 'kit-extras\projects\*') (Join-Path $Kit 'kit\projects') -Recurse -Force
Write-Host 'ok  kit\cast and kit\projects'

Say '5/7 Python 3.11 + packages (voice included, about 2 GB the first time)'
$Venv = Join-Path $Kit '.venv'
$Py   = Join-Path $Venv 'Scripts\python.exe'
if (-not (Test-Path $Py)) { uv venv --python 3.11 $Venv }
uv pip install --python $Py -r (Join-Path $Kit 'kit\requirements.txt') -r (Join-Path $Kit 'kit\requirements-voice.txt')

Say '6/7 Kit settings'
$cfg = [ordered]@{ blender = ($Blender -replace '\\', '/'); branding = $false }
$NoBom = New-Object System.Text.UTF8Encoding $false   # no BOM: Python's json and the skill loader need plain UTF-8
[IO.File]::WriteAllText((Join-Path $Kit 'kit\config.json'), ($cfg | ConvertTo-Json), $NoBom)
Write-Host 'ok  kit\config.json'

if (-not $NoSkill) {
    Say '7/7 Install the Claude Code skill'
    $SkillDir = Join-Path $env:USERPROFILE '.claude\skills\blox-shorts-blender'
    New-Item -ItemType Directory -Force $SkillDir | Out-Null
    $kitPath = (Join-Path $Kit 'kit') -replace '\\', '/'
    $text = [IO.File]::ReadAllText((Join-Path $Root 'skill\SKILL.md')).Replace('{{KIT}}', $kitPath)
    [IO.File]::WriteAllText((Join-Path $SkillDir 'SKILL.md'), $text, $NoBom)
    Write-Host "ok  skill installed: $SkillDir"
}

if ($Test) {
    Say 'Test render (about 3-5 minutes on an NVIDIA GPU)'
    Push-Location $Kit
    & $Py kit\run.py kit\projects\test10 all
    Pop-Location
    Write-Host "Video: $Kit\kit\projects\test10\out\test10.mp4"
}

Say 'Done'
Write-Host "Kit:    $Kit\kit"
Write-Host "Python: $Py"
Write-Host 'Open Claude Code and type:  /blox-shorts-blender a short about a kid whose shadow walks home without him'
