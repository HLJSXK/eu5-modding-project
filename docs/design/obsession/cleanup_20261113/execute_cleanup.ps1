param([switch]$Execute)
$ErrorActionPreference='Stop'
$workspace=[IO.Path]::GetFullPath('C:\Users\Hades\.codex\worktrees\obsession\eu5-modding-project')
$audit=Join-Path $workspace 'docs\design\obsession\cleanup_20261113'
$planPath=Join-Path $audit 'plan.json'
$plan=Get-Content -LiteralPath $planPath -Raw | ConvertFrom-Json
if ([IO.Path]::GetFullPath($plan.Workspace) -ne $workspace) { throw 'Wrong workspace' }
$targets=@($plan.Files | Where-Object Action -eq 'delete')
if ($targets.Count -ne 91) { throw 'Only the reviewed91-file list is authorized' }
function Check-Target($entry) {
    $path=(Resolve-Path -LiteralPath $entry.Path).ProviderPath
    if (-not $path.StartsWith($workspace+'\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Outside workspace' }
    $item=Get-Item -LiteralPath $path -Force
    if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Target is not an ordinary file' }
    $parent=$item.Directory
    while ($parent.FullName -ne $workspace) {
        if (-not $parent.FullName.StartsWith($workspace+'\',[StringComparison]::OrdinalIgnoreCase) -or ($parent.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Unsafe ancestor' }
        $parent=$parent.Parent
    }
    $hash=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($hash -ne $entry.SHA256 -or $item.Length -ne $entry.Bytes) { throw ('Changed target: '+$path) }
    return $path
}
# Check every target before the first mutation. No recursion or wildcard deletion.
foreach($entry in $targets) { $null=Check-Target $entry }
if (-not $Execute) { Write-Output 'All91 canonical paths, ancestors, sizes and SHA256 checked; no deletion performed'; exit 0 }
$retired=[ordered]@{version='obsession-retirement/1';workspace=$workspace;plan_sha256=(Get-FileHash -LiteralPath $planPath -Algorithm SHA256).Hash.ToLowerInvariant();status='executing';retired_files=[ordered]@{}}
$retiredPath=Join-Path $audit 'retired_files.json'
foreach($entry in $targets) {
    $path=Check-Target $entry
    Remove-Item -LiteralPath $path -Force -ErrorAction Stop
    if (Test-Path -LiteralPath $path) { throw ('Deletion not observed: '+$path) }
    $retired.retired_files[$entry.RelativePath]=[ordered]@{status='deleted';sha256=$entry.SHA256;bytes=[long]$entry.Bytes;canonical_path=$path;pre_delete_hash_verified=$true;deleted_utc=[DateTime]::UtcNow.ToString('o')}
    $temporary=$retiredPath+'.new'
    $retired | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath $temporary -Encoding utf8
    Move-Item -LiteralPath $temporary -Destination $retiredPath -Force
}
$retired.status='completed'
$retired | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath $retiredPath -Encoding utf8
[pscustomobject]@{DeletedFiles=$retired.retired_files.Count;DeletedBytes=($targets | Measure-Object Bytes -Sum).Sum;Audit=$retiredPath} | ConvertTo-Json
