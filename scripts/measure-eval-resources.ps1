param(
    [string]$JobName = '',
    [switch]$Attach,
    [string]$Namespace = 'rahbar',
    [string]$Endpoint = 'http://api-candidate:8000',
    [string]$Golden = 'golden-batch-b.jsonl',
    [int]$SampleSeconds = 5,
    [int]$TimeoutMinutes = 45
)

$ErrorActionPreference = 'Stop'
if (-not $JobName) { $JobName = 'resource-peak-' + (Get-Date -Format 'HHmmssfff') }
$resultsDir = Join-Path (Split-Path -Parent $PSScriptRoot) 'eval/results'
$csvPath = Join-Path $resultsDir "$jobName.csv"
$deadline = (Get-Date).AddMinutes($TimeoutMinutes)
$samples = New-Object System.Collections.Generic.List[object]
$writtenCount = 0
[System.IO.Directory]::CreateDirectory($resultsDir) | Out-Null

function Convert-CpuToMillicores([string]$Value) {
    if ($Value -match '^([0-9]+(?:\.[0-9]+)?)m$') { return [double]$Matches[1] }
    if ($Value -match '^([0-9]+(?:\.[0-9]+)?)$') { return ([double]$Matches[1] * 1000) }
    throw "Unrecognized CPU value: $Value"
}

function Convert-MemoryToMiB([string]$Value) {
    if ($Value -match '^([0-9]+(?:\.[0-9]+)?)(Ki|Mi|Gi)$') {
        $number = [double]$Matches[1]
        switch ($Matches[2]) {
            'Ki' { return ($number / 1024) }
            'Mi' { return $number }
            'Gi' { return ($number * 1024) }
        }
    }
    throw "Unrecognized memory value: $Value"
}

if (-not $Attach) {
    $ragopsScript = Join-Path $PSScriptRoot 'ragops.ps1'
    & $ragopsScript eval -Name $JobName -Endpoint $Endpoint -Golden $Golden
    if ($LASTEXITCODE -ne 0) { throw "Could not create evaluation Job $JobName." }
}
else {
    & kubectl -n $Namespace get job $JobName -o name | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "Job '$JobName' was not found. Pass its exact name without angle brackets or an extra prefix."
    }
}

Write-Host "Sampling Job $JobName every $SampleSeconds seconds. Keep this PowerShell window open until it finishes." -ForegroundColor Cyan
while ((Get-Date) -lt $deadline) {
    $podNames = & kubectl -n $Namespace get pods -l "job-name=$JobName" -o 'jsonpath={.items[*].metadata.name}'
    if ($LASTEXITCODE -eq 0 -and $podNames) {
        foreach ($podName in ($podNames -split '\s+' | Where-Object { $_ })) {
            $lines = & kubectl -n $Namespace top pod $podName --containers --no-headers 2>$null
            if ($LASTEXITCODE -eq 0) {
                foreach ($line in $lines) {
                    $columns = ($line -split '\s+') | Where-Object { $_ }
                    if ($columns.Count -ge 4) {
                        $samples.Add([pscustomobject]@{
                            Timestamp = (Get-Date).ToString('o')
                            Pod = $columns[0]
                            Container = $columns[1]
                            Cpu = $columns[2]
                            CpuMillicores = Convert-CpuToMillicores $columns[2]
                            Memory = $columns[3]
                            MemoryMiB = Convert-MemoryToMiB $columns[3]
                        })
                    }
                }
            }
        }
    }

    if ($samples.Count -gt $writtenCount) {
        $newSamples = @($samples | Select-Object -Skip $writtenCount)
        if (Test-Path -LiteralPath $csvPath) {
            $newSamples | Export-Csv -LiteralPath $csvPath -NoTypeInformation -Encoding UTF8 -Append
        }
        else {
            $newSamples | Export-Csv -LiteralPath $csvPath -NoTypeInformation -Encoding UTF8
        }
        $writtenCount = $samples.Count
    }

    $succeeded = & kubectl -n $Namespace get job $JobName -o 'jsonpath={.status.succeeded}'
    $failed = & kubectl -n $Namespace get job $JobName -o 'jsonpath={.status.failed}'
    if ($succeeded -eq '1') { break }
    if ($failed -and $failed -ne '0') {
        & kubectl -n $Namespace logs "job/$JobName"
        throw "Evaluation Job $JobName failed."
    }
    Start-Sleep -Seconds $SampleSeconds
}

if ((Get-Date) -ge $deadline) {
    if ($samples.Count -gt 0) { Write-Host "Partial samples saved to $csvPath" }
    throw "Timed out monitoring Job $JobName after $TimeoutMinutes minutes."
}
if ($samples.Count -eq 0) { throw 'No kubectl top samples were captured. If the Job has already completed, rerun without -Attach to capture a fresh run.' }

$peakCpu = $samples | Sort-Object CpuMillicores -Descending | Select-Object -First 1
$peakMemory = $samples | Sort-Object MemoryMiB -Descending | Select-Object -First 1

Write-Host "`nEvaluation Job completed: $JobName" -ForegroundColor Green
Write-Host "Samples captured: $($samples.Count)"
Write-Host ("Peak eval-container CPU: {0}m ({1}) at {2}" -f [math]::Round($peakCpu.CpuMillicores, 1), $peakCpu.Cpu, $peakCpu.Timestamp)
Write-Host ("Peak eval-container memory: {0} MiB ({1}) at {2}" -f [math]::Round($peakMemory.MemoryMiB, 1), $peakMemory.Memory, $peakMemory.Timestamp)
Write-Host "Sample log: $csvPath"
Write-Host "Evaluation output: kubectl -n $Namespace logs job/$JobName"
