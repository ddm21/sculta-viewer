<# Downloads the three.js files the viewer needs into vendor\ (ignored by git). Safe to re-run. #>
$ErrorActionPreference = 'Stop'
# Pinned: newer three.js releases split the library into different files.
$Base = 'https://cdn.jsdelivr.net/npm/three@0.170.0'
$Vendor = Join-Path $PSScriptRoot 'vendor'
$Files = [ordered]@{
  'three.module.min.js'                 = 'build/three.module.min.js'
  'addons/controls/OrbitControls.js'    = 'examples/jsm/controls/OrbitControls.js'
  'addons/loaders/GLTFLoader.js'        = 'examples/jsm/loaders/GLTFLoader.js'
  'addons/utils/BufferGeometryUtils.js' = 'examples/jsm/utils/BufferGeometryUtils.js'
  'addons/environments/RoomEnvironment.js' = 'examples/jsm/environments/RoomEnvironment.js'
  'LICENSE'                             = 'LICENSE'
}
foreach ($name in $Files.Keys) {
  $out = Join-Path $Vendor $name
  if (Test-Path -LiteralPath $out) { continue }
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $out) | Out-Null
  & curl.exe -L --fail --silent --show-error --compressed -o "$out.part" "$Base/$($Files[$name])"
  if ($LASTEXITCODE -ne 0) { throw "download failed: $($Files[$name])" }
  Move-Item -LiteralPath "$out.part" -Destination $out -Force
}
Write-Host "Sculta viewer files are in $Vendor"
