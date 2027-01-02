# Packs the games into .evo files, which Evisto opens with a double click.
# Usage: .\pack.ps1 [game ...] [-Output folder]    without a name: every folder with a presentation.json
param(
    [Parameter(Position = 0, ValueFromRemainingArguments)][string[]]$Games,
    [string]$Output
)

$ErrorActionPreference = 'Stop'
if (-not $Output) { $Output = Join-Path $PSScriptRoot 'evo' }
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem

# Development files, left out of the packages: folders at the root of a game, then names at any depth.
$rootFolders = 'tests', 'probes', 'docs', 'dev'
$anywhere = '(^|/)(\.[^/]*|__pycache__|[^/]*\.pyc)(/|$)'

if (-not $Games) {
    $Games = Get-ChildItem $PSScriptRoot -Directory |
        Where-Object { Test-Path (Join-Path $_.FullName 'presentation.json') } | ForEach-Object Name
}
$Output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)
New-Item -ItemType Directory -Force $Output | Out-Null

foreach ($game in $Games) {
    $name = $game.Trim('.', '\', '/')
    $folder = Join-Path $PSScriptRoot $name
    if (-not (Test-Path (Join-Path $folder 'presentation.json'))) { throw "No presentation.json in $folder" }
    $target = Join-Path $Output "$name.evo"
    $partial = "$target.tmp"
    if (Test-Path $partial) { Remove-Item $partial }
    $archive = [IO.Compression.ZipFile]::Open($partial, 'Create')
    try {
        foreach ($file in Get-ChildItem $folder -Recurse -File | Sort-Object FullName) {
            # The names of a zip use forward slashes, which Compress-Archive does not guarantee.
            $entry = $file.FullName.Substring($folder.Length + 1).Replace('\', '/')
            if ($entry -match $anywhere -or $entry.Contains('/') -and $rootFolders -contains $entry.Split('/')[0]) { continue }
            [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive, $file.FullName, $entry, 'Optimal')
        }
    }
    finally { $archive.Dispose() }
    Move-Item -Force $partial $target
    $version = (Get-Content -Raw -Encoding UTF8 (Join-Path $folder 'presentation.json') | ConvertFrom-Json).meta.version
    '{0}  {1}  {2:N0} KB' -f $target, $version, ((Get-Item $target).Length / 1KB)
}
