param(
    [string]$Namespace = 'rahbar',
    [string]$Collection = 'rahbar-replacement-demo',
    [string]$JobPrefix = 'replacement-demo'
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$demoRoot = Join-Path $repoRoot 'eval/replacement-demo'
$initialDir = Join-Path $demoRoot 'initial'
$updatedDir = Join-Path $demoRoot 'updated'
$inputOnPvc = '/lake/assignment3-replacement/input'
$lakeOnPvc = '/lake/assignment3-replacement/state'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Write-Utf8File([string]$Path, [string]$Content) {
    [System.IO.Directory]::CreateDirectory((Split-Path -Parent $Path)) | Out-Null
    [System.IO.File]::WriteAllText($Path, $Content, $utf8NoBom)
}

function Invoke-Kubectl([string[]]$KubectlArgs) {
    & kubectl @KubectlArgs
    if ($LASTEXITCODE -ne 0) {
        throw "kubectl failed: kubectl $($KubectlArgs -join ' ')"
    }
}

function Copy-DirectoryFilesToPod([string]$LocalDirectory, [string]$Pod, [string]$RemoteDirectory) {
    $previousLocation = Get-Location
    try {
        Set-Location $repoRoot
        $directoryName = Split-Path -Leaf $LocalDirectory
        Get-ChildItem -LiteralPath $LocalDirectory -File | ForEach-Object {
            $localPath = ".\eval\replacement-demo\$directoryName\$($_.Name)"
            Invoke-Kubectl @('cp', '-n', $Namespace, $localPath, "${Pod}:$RemoteDirectory/$($_.Name)")
        }
    }
    finally {
        Set-Location $previousLocation
    }
}

function Set-JobEnvironment($Container, [hashtable]$Values) {
    $kept = @($Container.env | Where-Object { -not $Values.ContainsKey($_.name) })
    $added = @()
    foreach ($key in $Values.Keys) {
        $added += @{ name = $key; value = [string]$Values[$key] }
    }
    $Container.env = @($kept + $added)
}

function Start-ReplacementJob([string]$JobName, [string]$Phase) {
    $raw = & kubectl -n $Namespace create job $JobName --from=cronjob/ragops-ingest --dry-run=client -o json
    if ($LASTEXITCODE -ne 0) { throw "Could not create Job template for $JobName." }
    $job = ($raw -join "`n") | ConvertFrom-Json
    Set-JobEnvironment $job.spec.template.spec.containers[0] @{
        CORPUS_DIR = $inputOnPvc
        RAGOPS_LAKE = $lakeOnPvc
        CHROMA_COLLECTION = $Collection
    }
    $payload = $job | ConvertTo-Json -Depth 100
    $payload | & kubectl apply -f -
    if ($LASTEXITCODE -ne 0) { throw "Could not apply Job $JobName." }
    Invoke-Kubectl @('-n', $Namespace, 'wait', '--for=condition=complete', "job/$JobName", '--timeout=600s')
    Invoke-Kubectl @('-n', $Namespace, 'logs', "job/$JobName")
}

# The synthetic document makes the version change easy to verify and avoids touching live data.
$oldText = "# Student Services Desk`n`nThe student services desk opens at 9:00 AM on weekdays.`n"
$newText = "# Student Services Desk`n`nThe student services desk opens at 10:00 AM on weekdays.`n"
$oldManifest = @(@{
    file = 'student-services-2026.md'; source = 'student-services-2026.md'
    title = 'Student Services Desk'; doc_id = 'student-services'
    doc_version = '2026'; page_count = 1
})
$updatedManifest = @(
    $oldManifest[0],
    @{
        file = 'student-services-2027.md'; source = 'student-services-2027.md'
        title = 'Student Services Desk'; doc_id = 'student-services'
        doc_version = '2027'; page_count = 1
    }
)

Write-Utf8File (Join-Path $initialDir 'student-services-2026.md') $oldText
Write-Utf8File (Join-Path $initialDir '_index.json') (ConvertTo-Json -InputObject $oldManifest -Depth 5)
Write-Utf8File (Join-Path $updatedDir 'student-services-2026.md') $oldText
Write-Utf8File (Join-Path $updatedDir 'student-services-2027.md') $newText
Write-Utf8File (Join-Path $updatedDir '_index.json') (ConvertTo-Json -InputObject $updatedManifest -Depth 5)

$existing = & kubectl -n $Namespace get jobs -o "jsonpath={range .items[*]}{.metadata.name}{' '}{end}"
if ($LASTEXITCODE -ne 0) { throw 'Cannot list Jobs in the target namespace.' }
if ($existing -match "(^|\s)$([regex]::Escape($JobPrefix))-initial(\s|$)" -or
    $existing -match "(^|\s)$([regex]::Escape($JobPrefix))-updated(\s|$)") {
    throw "A Job using prefix '$JobPrefix' already exists. Choose a new -JobPrefix and rerun."
}

$pod = & kubectl -n $Namespace get pods -l traffic=live -o 'jsonpath={.items[0].metadata.name}'
if ($LASTEXITCODE -ne 0 -or -not $pod) { throw 'No running live API pod was found to access the shared RAGOps PVC.' }
Invoke-Kubectl @('-n', $Namespace, 'exec', $pod, '--', 'mkdir', '-p', $inputOnPvc, $lakeOnPvc)

Write-Host "`n=== Phase 1: index version 2026 into isolated collection $Collection ===" -ForegroundColor Cyan
Copy-DirectoryFilesToPod $initialDir $pod $inputOnPvc
Start-ReplacementJob "$JobPrefix-initial" 'initial'

Write-Host "`n=== Phase 2: add version 2027; expect 2026 archived and 2027 indexed ===" -ForegroundColor Cyan
Copy-DirectoryFilesToPod $updatedDir $pod $inputOnPvc
Start-ReplacementJob "$JobPrefix-updated" 'updated'

Write-Host "`nDemo complete. The live collection was not changed. Capture this output for the report appendix." -ForegroundColor Green
