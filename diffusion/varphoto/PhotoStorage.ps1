# Apply storage settings to this PowerShell process and children only.
# No system settings, network connections, file moves or deletions.
[CmdletBinding()]
param(
    [string]$Store = 'E:\Glyphs\Neuron-Research',
    [ValidateRange(0,1000000)][double]$PlannedGiB = 0
)
$ErrorActionPreference = 'Stop'
if (-not [System.IO.Path]::IsPathFullyQualified($Store)) {throw 'Choose the absolute path of an existing photo store.'}
$folder = Get-Item -LiteralPath $Store -Force -ErrorAction Stop
if (-not $folder.PSIsContainer) {throw 'The photo store must be a directory.'}
$volume = [System.IO.Path]::GetPathRoot($folder.FullName)
if ($volume -eq [System.IO.Path]::GetPathRoot($env:SystemRoot)) {throw 'Choose the data volume instead of the Windows volume.'}
if ($folder.FullName -eq $volume) {throw 'Use a dedicated research directory.'}
for ($item=$folder; $null -ne $item; $item=$item.Parent) {
    if ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {throw "Use a physical store path with no redirected parent. Check $($item.FullName)."}
}
$disk = [System.IO.DriveInfo]::new($volume)
if (-not $disk.IsReady -or $disk.AvailableFreeSpace -le $PlannedGiB*1GB) {throw 'The selected data volume is unavailable or too small for this run.'}
$paths = [ordered]@{
    NEURON_STORE=''
    TEMP='tmp'
    TMP='tmp'
    TMPDIR='tmp'
    HF_HOME='hf'
    HF_HUB_CACHE='hf\hub'
    HF_DATASETS_CACHE='hf\datasets'
    HF_XET_CACHE='hf\xet'
    TORCH_HOME='torch'
    TORCHINDUCTOR_CACHE_DIR='torch\inductor'
    TRITON_CACHE_DIR='torch\triton'
    CUDA_CACHE_PATH='cuda'
    XDG_CACHE_HOME='cache'
    PIP_CACHE_DIR='pip'
    UV_CACHE_DIR='uv'
}
foreach ($child in ($paths.Values | Sort-Object -Unique)) {
    $root = $folder.FullName
    foreach ($part in $child.Split('\',[System.StringSplitOptions]::RemoveEmptyEntries)) {
        $root = Join-Path $root $part
        if (-not (Test-Path -LiteralPath $root)) {[void][System.IO.Directory]::CreateDirectory($root)}
        $entry = Get-Item -LiteralPath $root -Force
        if (-not $entry.PSIsContainer -or ($entry.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {throw "Unexpected storage redirection at $root"}
    }
}
foreach ($p in $paths.GetEnumerator()) {
    $path = [System.IO.Path]::Combine($folder.FullName,$p.Value)
    [System.Environment]::SetEnvironmentVariable($p.Key,$path,[System.EnvironmentVariableTarget]::Process)
}
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONUTF8='1'
[pscustomobject]@{
    Store=$env:NEURON_STORE
    Temporary=$env:TEMP
    HubCache=$env:HF_HUB_CACHE
    FreeGiB=[math]::Round($disk.AvailableFreeSpace/1GB,2)
    PlannedGiB=$PlannedGiB
}
