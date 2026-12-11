# Blox Shorts - one-time setup for Windows.
# Run from this folder:  powershell -ExecutionPolicy Bypass -File .\setup.ps1
#   -Engine all | blender | threejs | mixed   which engines to install (asks when left out; several: -Engine blender,threejs)
#   -Library <folder>   where the 3D asset library goes for the mixed engine (default: .\asset-library, about 2 GB)
#   -SkipLibrary        mixed engine without building the library (its demo models still work)
#   -Test               render a short test video with each installed engine at the end
param([string[]]$Engine, [string]$Library, [switch]$SkipLibrary, [switch]$Test, [switch]$NoSkill)

$ErrorActionPreference = 'Continue'   # native tools print progress on stderr; real failures are caught by Ok()
$Root     = $PSScriptRoot
$Kit      = Join-Path $Root 'blox-studio'
$Upstream = 'https://github.com/BetaVersionHQ/beta-version-blox-studio'
$Commit   = '7142ea3a5b8daee3df8248a491de429b4decbf12'   # the version patches/blox-shorts.patch was made for
if (-not $Library) { $Library = Join-Path $Root 'asset-library' }
$NoBom    = New-Object System.Text.UTF8Encoding $false   # Python's json and the skill loader need UTF-8 without BOM

function Ok($what) { if ($LASTEXITCODE) { throw "$what failed (exit code $LASTEXITCODE) - see the lines above" } }
function Say($m)  { Write-Host "`n== $m" -ForegroundColor Cyan }
function Have($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function Need($cmd, $wingetId, $label) {
    if (Have $cmd) { Write-Host "ok  $label"; return }
    Write-Host "missing  $label - installing with winget ($wingetId)" -ForegroundColor Yellow
    winget install --id $wingetId -e --accept-source-agreements --accept-package-agreements
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
    if (-not (Have $cmd)) { throw "$label installed but not on PATH yet. Close this window, open a new one and run setup.ps1 again." }
}
function Find-Blender {
    $b = $env:BLENDER
    if (-not $b) { $b = Get-ChildItem 'C:\Program Files\Blender Foundation\*\blender.exe' -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName }
    if (-not $b) {
        Write-Host 'missing  Blender - installing with winget' -ForegroundColor Yellow
        winget install --id BlenderFoundation.Blender -e --accept-source-agreements --accept-package-agreements
        $b = Get-ChildItem 'C:\Program Files\Blender Foundation\*\blender.exe' | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
    }
    if (-not $b) { throw 'Blender not found. Install Blender 5.2 or newer, set $env:BLENDER to blender.exe and run again.' }
    Write-Host "ok  Blender: $b"; return $b
}

# ---------- which engines
if (-not $Engine) {
    Write-Host "`nWhich engines do you want?" -ForegroundColor Cyan
    Write-Host '  1  all       (recommended: Claude asks which one to use for each video)'
    Write-Host '  2  blender   Blox Studio kit: best light, rain and storms (~4 GB with the voice)'
    Write-Host '  3  threejs   fast browser engine, live preview, cartoon faces (~300 MB)'
    Write-Host '  4  mixed     three.js + real 3D models from a free asset library (~2 GB library)'
    $pick = Read-Host 'Number (Enter = 1)'
    $Engine = @{ '' = 'all'; '1' = 'all'; '2' = 'blender'; '3' = 'threejs'; '4' = 'mixed' }[$pick]
    if (-not $Engine) { $Engine = $pick }
}
$E = @($Engine -split ',' | ForEach-Object { $_.Trim().ToLower() })
if ($E -contains 'all') { $E = @('blender', 'threejs', 'mixed') }
$DoBlender = $E -contains 'blender'; $DoMixed = $E -contains 'mixed'; $DoThree = ($E -contains 'threejs') -or $DoMixed
Write-Host "engines: $($E -join ', ')"

Say 'Tools'
Need git    'Git.Git'      'Git'
Need ffmpeg 'Gyan.FFmpeg'  'ffmpeg'
Need uv     'astral-sh.uv' 'uv (installs the right Python versions)'
if ($DoThree) { Need node 'OpenJS.NodeJS.LTS' 'Node.js' }
$Blender = $null
if ($DoBlender -or ($DoMixed -and -not $SkipLibrary)) { $Blender = Find-Blender }

# ---------- Blender engine
$Py = Join-Path $Kit '.venv\Scripts\python.exe'
if ($DoBlender) {
    Say 'Blender engine: download the Blox Studio kit (MIT, by Beta Version)'
    if (-not (Test-Path $Kit)) { git clone $Upstream $Kit; Ok 'downloading the kit' }
    git -C $Kit fetch --quiet origin
    $dirty = git -C $Kit status --porcelain --untracked-files=no
    if ($dirty) { Write-Host 'kit already patched (local changes found) - skipping checkout and patch' }
    else {
        git -C $Kit checkout --quiet $Commit
        git -C $Kit apply --whitespace=nowarn (Join-Path $Root 'patches\blox-shorts.patch'); Ok 'applying the patch'
        Write-Host 'ok  Blox Shorts changes applied (cast looks, dances, blackout, dive camera, branding switch)'
    }
    Copy-Item (Join-Path $Root 'kit-extras\cast') (Join-Path $Kit 'kit') -Recurse -Force
    Copy-Item (Join-Path $Root 'kit-extras\projects\*') (Join-Path $Kit 'kit\projects') -Recurse -Force
    Write-Host 'ok  cast and example projects'

    Say 'Blender engine: Python 3.11 + packages (voice included, about 2 GB the first time)'
    if (-not (Test-Path $Py)) { uv venv --python 3.11 (Join-Path $Kit '.venv') }
    uv pip install --python $Py -r (Join-Path $Kit 'kit\requirements.txt') -r (Join-Path $Kit 'kit\requirements-voice.txt'); Ok 'installing the kit packages'
    $cfg = [ordered]@{ blender = ($Blender -replace '\\', '/'); branding = $false }
    [IO.File]::WriteAllText((Join-Path $Kit 'kit\config.json'), ($cfg | ConvertTo-Json), $NoBom)
    Write-Host 'ok  kit\config.json'
}

# ---------- three.js + mixed engines
$Tools = Join-Path $Root '.venv-tools\Scripts\python.exe'
if ($DoThree) {
    Say 'three.js engine: packages for the film templates'
    foreach ($t in @('engines\threejs\template') + $(if ($DoMixed) { 'engines\mixed\template' })) {
        Push-Location (Join-Path $Root $t); npm install --no-fund --no-audit --loglevel=error; $c = $LASTEXITCODE; Pop-Location; $LASTEXITCODE = $c; Ok "npm install in $t"
        Write-Host "ok  $t"
    }
    Say 'three.js engine: voice timing tools (faster-whisper)'
    if (-not (Test-Path $Tools)) { uv venv --python 3.11 (Join-Path $Root '.venv-tools') }
    uv pip install --python $Tools faster-whisper numpy; Ok 'installing faster-whisper'
}
if ($DoMixed -and -not $SkipLibrary) {
    Say "Mixed engine: build the 3D asset library in $Library (about 2 GB, 30-60 minutes; run again to resume)"
    & $Tools (Join-Path $Root 'assets\build_library.py') $Library --blender $Blender; Ok 'building the asset library'
}

# ---------- the Claude Code skill
if (-not $NoSkill) {
    Say 'Install the Claude Code skill (/blox-shorts)'
    $SkillDir = Join-Path $env:USERPROFILE '.claude\skills\blox-shorts'
    New-Item -ItemType Directory -Force (Join-Path $SkillDir 'engines') | Out-Null
    $map = @{ '{{ROOT}}' = ($Root -replace '\\', '/'); '{{KIT}}' = ((Join-Path $Kit 'kit') -replace '\\', '/'); '{{LIBRARY}}' = ($Library -replace '\\', '/') }
    foreach ($f in @('SKILL.md', 'engines\blender.md', 'engines\threejs.md', 'engines\mixed.md')) {
        $text = [IO.File]::ReadAllText((Join-Path $Root "skill\$f"))
        foreach ($k in $map.Keys) { $text = $text.Replace($k, $map[$k]) }
        [IO.File]::WriteAllText((Join-Path $SkillDir $f), $text, $NoBom)
    }
    Write-Host "ok  skill installed: $SkillDir"
}

# ---------- tests
if ($Test) {
    if ($DoBlender) {
        Say 'Test: Blender engine (about 3-5 minutes on an NVIDIA GPU)'
        Push-Location $Kit; & $Py kit\run.py kit\projects\test10 all; Pop-Location
        Write-Host "Video: $Kit\kit\projects\test10\out\test10.mp4"
    }
    foreach ($t in @($(if ($DoThree) { 'threejs' }), $(if ($DoMixed) { 'mixed' })) | Where-Object { $_ }) {
        Say "Test: $t engine (about 1 minute)"
        Push-Location (Join-Path $Root "engines\$t\template"); node render.js 2; Pop-Location
        Write-Host "Video: $Root\engines\$t\template\render\template.mp4"
    }
}

Say 'Done'
Write-Host 'Open Claude Code (restart it if it was open) and type:'
Write-Host '  /blox-shorts In this town, your shadow only follows you if you told the truth today.'
