param(
    [string]$CatalogDirectory = (Join-Path $PSScriptRoot '..\BANCO_DE_DADOS_')
)

$ErrorActionPreference = 'Stop'

$rules = [ordered]@{
    'Cpu.sql' = '^(?i)(?=.*,)\s*(?:Intel\s+Xeon|AMD\s+(?:Ryzen\s+)?Threadripper|AMD\s+EPYC|AMD\s+Opteron)'
    'RAM.sql' = '^(?i)(?=.*[,]).*(?:FB[ -]?DIMM|KRDIMM|LR[ -]?DIMM|\bRDIMM\b|\bRegistered\b|\bECC\b|Server Memory)'
    'Motherboard.sql' = '^(?i)(?=.*[,]).*(?:SSI\s+EEB|SSI\s+CEB|Proprietary|LGA\s?3647|LGA\s?4189|\bSP3\b|sWRX8|sTR5|sTRX4|\bTR4\b|\bC[2-6][0-9]{2}\b|Integrated\s+Xeon|\bECC\b)'
    'VideoCard.sql' = '^(?i)(?=.*[,]).*(?:\bTesla\b|\bQuadro\b|\bA100\b|\bH100\b|\bL40\b|\bA40\b|RTX\s+6000\s+Ada|\bA6000\b|Radeon\s+Pro|Radeon\s+Instinct|\bMI(?:100|200)\b|RTX\s+A-Series|RTX\s+A(?:400|1000|2000|4000|4500|5000|5500))'
    'ssd.sql' = '^(?i)(?=.*[,]).*(?:\bSAS\b|\bU\.2\b|\bU\.3\b|\bEDSFF\b)'
}

$utf8WithoutBom = [System.Text.UTF8Encoding]::new($false)

foreach ($entry in $rules.GetEnumerator()) {
    $path = Join-Path $CatalogDirectory $entry.Key
    if (-not (Test-Path -LiteralPath $path)) {
        throw "Arquivo de catalogo nao encontrado: $path"
    }

    $lines = [System.IO.File]::ReadAllLines($path)
    $kept = @($lines | Where-Object { $_ -notmatch $entry.Value })
    $removed = $lines.Count - $kept.Count

    if ($removed -gt 0) {
        [System.IO.File]::WriteAllLines($path, $kept, $utf8WithoutBom)
    }

    Write-Output ("{0}: {1} registro(s) removido(s)" -f $entry.Key, $removed)
}
