param(
  [Parameter(Mandatory=$true)]
  [string[]] $Pages,

  [string] $OutputDir = "outputs/demo-screenshots",
  [int] $Width = 1600,
  [int] $Height = 1200,
  [string] $ChromePath = ""
)

if (-not $ChromePath) {
  $candidates = @(
    "C:\Program Files\Google\Chrome\Application\chrome.exe",
    "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Microsoft\Edge\Application\msedge.exe"
  )
  $ChromePath = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}

if (-not $ChromePath -or -not (Test-Path $ChromePath)) {
  throw "Chrome or Edge executable was not found. Pass -ChromePath explicitly."
}

$root = (Get-Location).Path
$resolvedOutput = if ([System.IO.Path]::IsPathRooted($OutputDir)) { $OutputDir } else { Join-Path $root $OutputDir }
New-Item -ItemType Directory -Force $resolvedOutput | Out-Null

$index = 1
foreach ($page in $Pages) {
  $pagePath = if ([System.IO.Path]::IsPathRooted($page)) { $page } else { Join-Path $root $page }
  if (-not (Test-Path $pagePath)) {
    Write-Warning "Skipping missing page: $pagePath"
    continue
  }

  $name = "{0:D2}-{1}.png" -f $index, ([System.IO.Path]::GetFileNameWithoutExtension($pagePath) -replace '[^\w\-]+','-')
  $out = Join-Path $resolvedOutput $name
  $url = "file:///" + ($pagePath -replace "\\", "/")

  & $ChromePath --headless=new --disable-gpu --hide-scrollbars "--window-size=$Width,$Height" "--screenshot=$out" $url | Out-Null
  $index++
}

Get-ChildItem $resolvedOutput | Select-Object Name,Length,LastWriteTime
