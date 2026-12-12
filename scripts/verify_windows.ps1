param(
    [switch]$InstallDependencies,
    [ValidateSet("cpu", "cuda")]
    [string]$Device = "cpu",
    [switch]$SkipFullPipeline
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

$results = New-Object System.Collections.Generic.List[object]
$outputDir = Join-Path $repoRoot "outputs"
New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

function Invoke-VerificationStage {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][scriptblock]$Action
    )
    Write-Host ""
    Write-Host "=== $Name ===" -ForegroundColor Cyan
    $started = Get-Date
    try {
        & $Action
        $exitCode = $LASTEXITCODE
        if ($null -ne $exitCode -and $exitCode -ne 0) {
            throw "Command returned exit code $exitCode"
        }
        $results.Add([pscustomobject]@{
            stage = $Name
            status = "PASS"
            duration_seconds = [math]::Round(((Get-Date) - $started).TotalSeconds, 2)
            error = $null
        })
        Write-Host "PASS: $Name" -ForegroundColor Green
    }
    catch {
        $results.Add([pscustomobject]@{
            stage = $Name
            status = "FAIL"
            duration_seconds = [math]::Round(((Get-Date) - $started).TotalSeconds, 2)
            error = $_.Exception.Message
        })
        Write-Host "FAIL: $Name - $($_.Exception.Message)" -ForegroundColor Red
    }
}

if ($InstallDependencies) {
    Invoke-VerificationStage "Install Python dependencies" {
        python -m pip install -e ".[voice,audio,dev]"
    }
}

Invoke-VerificationStage "Collect Windows hardware report" {
    aivs hardware-check --out (Join-Path $outputDir "windows_hardware_report.json")
}

Invoke-VerificationStage "Validate sample storyboard" {
    aivs validate-story "examples/storyboard_demo.json"
}

$renderSmoke = Join-Path $outputDir "windows_render_smoke.mp4"
Invoke-VerificationStage "Render silent storyboard smoke test" {
    aivs render "examples/storyboard_demo.json" --out $renderSmoke
}

Invoke-VerificationStage "Deep-check silent render" {
    aivs qc $renderSmoke --width 720 --height 1280 --fps 24 --deep --out (Join-Path $outputDir "windows_render_qc.json")
}

if (-not $SkipFullPipeline) {
    $fullOutput = Join-Path $outputDir "windows_full_pipeline.mp4"
    Invoke-VerificationStage "Run full Hindi voice, alignment, captions and render pipeline" {
        aivs produce "examples/storyboard_demo.json" "examples/dialogue_script.json" --out $fullOutput --model tiny --language hi --device $Device --tts-engine edge
    }
    Invoke-VerificationStage "Deep-check final audio/video output" {
        aivs qc $fullOutput --require-audio --deep --out (Join-Path $outputDir "windows_full_pipeline_qc.json")
    }
}

$summaryPath = Join-Path $outputDir "windows_verification_summary.json"
$summary = [pscustomobject]@{
    machine_os = [System.Environment]::OSVersion.VersionString
    powershell = $PSVersionTable.PSVersion.ToString()
    device_mode = $Device
    full_pipeline_requested = (-not $SkipFullPipeline)
    completed_at_utc = (Get-Date).ToUniversalTime().ToString("o")
    stages = @($results)
    passed = @($results | Where-Object { $_.status -eq "PASS" }).Count
    failed = @($results | Where-Object { $_.status -eq "FAIL" }).Count
}
$summary | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 $summaryPath
Write-Host ""
Write-Host "Verification summary: $summaryPath"
Write-Host "Passed: $($summary.passed) | Failed: $($summary.failed)"

if ($summary.failed -gt 0) {
    exit 1
}
