param(
    [string]$OllamaModel = 'qwen2.5:7b',
    [switch]$PullModel
)

$ErrorActionPreference = 'Continue'

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

Write-Output "Restored KnowledgeGraph root: $repoRoot"
Write-Output ""
Write-Output "Checking core tools..."

$checks = @()

function Add-Check {
    param([string]$Name, [scriptblock]$Command)
    try {
        $value = & $Command
        $script:checks += [PSCustomObject]@{ name = $Name; status = 'OK'; value = ($value -join "`n") }
    } catch {
        $script:checks += [PSCustomObject]@{ name = $Name; status = 'MISSING_OR_FAILED'; value = $_.Exception.Message }
    }
}

Add-Check 'python' { python --version }
Add-Check 'docker' { docker --version }
Add-Check 'ollama' { ollama --version }

if ($PullModel) {
    Write-Output "Pulling Ollama model: $OllamaModel"
    ollama pull $OllamaModel
}

Add-Check "ollama model $OllamaModel" { ollama list | Select-String -Pattern ([regex]::Escape($OllamaModel)) }

$checks | Format-Table -AutoSize

Write-Output ""
Write-Output "Recommended environment for PII Redactor on this GPU machine:"
Write-Output '$env:PIIR_BACKEND = "ollama"'
Write-Output "`$env:PIIR_OLLAMA_MODEL = `"$OllamaModel`""
Write-Output '$env:PIIR_OLLAMA_URL = "http://127.0.0.1:11434"'
Write-Output '$env:PIIR_LLM_TIMEOUT_SECONDS = "600"'
Write-Output '$env:PIIR_LLM_RETRIES = "1"'
Write-Output '$env:PIIR_FAIL_ON_LLM_ERROR = "true"'

Write-Output ""
Write-Output "Fast validation command:"
Write-Output 'Set-Location .\tools\pii-redactor'
Write-Output 'python -m compileall -q pii_redactor api scale-tests'

Write-Output ""
Write-Output "Full validation command:"
Write-Output "python scale-tests\run_production_gate.py --registry scale-tests\fixtures\registry-autonomous.json --include-ollama --ollama-model $OllamaModel --out scale-tests\runs\gpu-restore-production-gate"
