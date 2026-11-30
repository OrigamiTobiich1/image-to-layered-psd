param(
 [Parameter(Mandatory)][string]$Python,
 [Parameter(Mandatory)][string]$Source,
 [Parameter(Mandatory)][string]$Work,
 [Parameter(Mandatory)][string]$BuildScript,
 [Parameter(Mandatory)][string]$Preview,
 [Parameter(Mandatory)][string]$Regions,
 [string[]]$PrepareOptions=@(),
 [int]$TimeoutSeconds=900
)
$ErrorActionPreference='Stop'
$quality=Join-Path $PSScriptRoot quality.py
& $Python $quality prepare $Source $Work @PrepareOptions
if ($LASTEXITCODE) {throw 'Quality intake failed'}
# The project JSX consumes the reviewed plan, source and prepared reference.
$started=[datetime]::UtcNow
& (Join-Path $PSScriptRoot run-photoshop.ps1) -Script $BuildScript -Log (Join-Path $Work photoshop.log) -TimeoutSeconds $TimeoutSeconds
if (!(Test-Path -LiteralPath $Preview) -or (Get-Item -LiteralPath $Preview).LastWriteTimeUtc -lt $started.AddSeconds(-2)) {throw 'Missing fresh PSD export'}
& $Python $quality proof $Source $Work --regions $Regions --preview $Preview
if ($LASTEXITCODE) {throw 'Quality proof failed'}
