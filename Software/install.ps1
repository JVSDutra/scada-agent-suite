<#
.SYNOPSIS
    Instalador multi-cliente (Codex, Antigravity, Claude Code e Qwen Code) para draft-scada-agent-suite.
.DESCRIPTION
    Cria venv Python x64 (e opcionalmente x86 para E3DataAccess COM 32-bit), instala as 3 skills
    e faz merge idempotente (com backup previo) das configuracoes MCP nos clientes selecionados.
.EXAMPLE
    .\Software\install.ps1 -WhatIf
    .\Software\install.ps1 -Clients codex,antigravity,claude,qwen
    .\Software\install.ps1 -Python32 "C:\Python312-32\python.exe" -Clients codex,claude
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string[]]$Clients = @("codex", "antigravity", "claude", "qwen"),
    [string]$Python64 = "python",
    [string]$Python32 = "",
    [switch]$SkipVenv,
    [switch]$Uninstall
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$SkillsSrc = Join-Path $RepoRoot "Software\skills"
$SkillNames = @("milpatec-control-expert", "milpatec-elipse-e3", "scada-sync-ot-gate")
$Timestamp = Get-Date -Format "yyyyMMdd-HHmmss"

function Backup-IfExists {
    param([string]$FilePath)
    if (Test-Path $FilePath) {
        $bak = "$FilePath.bak-$Timestamp"
        if ($PSCmdlet.ShouldProcess($FilePath, "Backup para $bak")) {
            Copy-Item -Path $FilePath -Destination $bak -Force
        }
    }
}

function ConvertTo-Hashtable {
    param([Parameter(ValueFromPipeline)]$InputObject)
    if ($null -eq $InputObject) { return $null }
    if ($InputObject -is [System.Collections.IDictionary]) {
        $ht = [ordered]@{}
        foreach ($k in $InputObject.Keys) { $ht[$k] = ConvertTo-Hashtable $InputObject[$k] }
        return $ht
    }
    if ($InputObject -is [PSCustomObject]) {
        $ht = [ordered]@{}
        foreach ($p in $InputObject.PSObject.Properties) { $ht[$p.Name] = ConvertTo-Hashtable $p.Value }
        return $ht
    }
    if ($InputObject -is [System.Collections.IEnumerable] -and -not ($InputObject -is [string])) {
        $list = @()
        foreach ($item in $InputObject) { $list += ,(ConvertTo-Hashtable $item) }
        return $list
    }
    return $InputObject
}

function Merge-JsonMcp {
    param(
        [string]$TargetPath,
        [string]$E3PythonExe,
        [bool]$EnsureAgentsContext = $false
    )
    $dir = Split-Path $TargetPath -Parent
    if (-not (Test-Path $dir)) {
        if ($PSCmdlet.ShouldProcess($dir, "Criar diretorio")) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
        }
    }

    $data = [ordered]@{}
    if (Test-Path $TargetPath) {
        Backup-IfExists -FilePath $TargetPath
        $raw = Get-Content -Path $TargetPath -Raw -Encoding UTF8
        if ($raw.Trim()) {
            $parsed = $raw | ConvertFrom-Json
            $data = ConvertTo-Hashtable $parsed
        }
    }

    if (-not $data.Contains("mcpServers") -or -not ($data["mcpServers"] -is [System.Collections.IDictionary])) {
        $data["mcpServers"] = [ordered]@{}
    }

    $e3Script = (Join-Path $RepoRoot "Software\mcp\e3_live_mcp.py").Replace("\", "/")
    $e3Py = $E3PythonExe.Replace("\", "/")

    if ($Uninstall) {
        $data["mcpServers"].Remove("e3-live")
        $data["mcpServers"].Remove("control-expert")
    } else {
        $data["mcpServers"]["e3-live"] = [ordered]@{
            command = $e3Py
            args    = @($e3Script)
            env     = [ordered]@{
                E3_MCP_PROFILE      = "offline"
                E3_MCP_ENABLE_WRITE = "0"
            }
        }
        $data["mcpServers"]["control-expert"] = [ordered]@{
            command = "uvx"
            args    = @("--from", "control-expert-mcp==0.9.1", "control-expert-mcp")
            env     = [ordered]@{
                CE_MCP_ENABLE_ONLINE = "0"
            }
        }
        if ($EnsureAgentsContext) {
            if (-not $data.Contains("context")) { $data["context"] = [ordered]@{} }
            $fn = @()
            if ($data["context"].Contains("fileName")) { $fn = @($data["context"]["fileName"]) }
            if ($fn -notcontains "AGENTS.md") { $fn = @("AGENTS.md") + $fn }
            $data["context"]["fileName"] = $fn
        }
    }

    if ($PSCmdlet.ShouldProcess($TargetPath, "Gravar configuracao MCP JSON")) {
        $json = $data | ConvertTo-Json -Depth 10
        Set-Content -Path $TargetPath -Value $json -Encoding UTF8
    }
}

function Sync-Skills {
    param([string]$TargetSkillsRoot)
    if (-not (Test-Path $TargetSkillsRoot)) {
        if ($PSCmdlet.ShouldProcess($TargetSkillsRoot, "Criar pasta de skills")) {
            New-Item -ItemType Directory -Path $TargetSkillsRoot -Force | Out-Null
        }
    }
    foreach ($name in $SkillNames) {
        $src = Join-Path $SkillsSrc $name
        $dst = Join-Path $TargetSkillsRoot $name
        if ($Uninstall) {
            if (Test-Path $dst) {
                if ($PSCmdlet.ShouldProcess($dst, "Remover skill")) {
                    Remove-Item -Path $dst -Recurse -Force
                }
            }
        } elseif (Test-Path $src) {
            if ($PSCmdlet.ShouldProcess($dst, "Instalar/atualizar skill $name")) {
                Copy-Item -Path $src -Destination $dst -Recurse -Force
            }
        }
    }
}

# 1. Ambientes Python (.venv64 e opcional .venv32 para E3DataAccess COM)
$Venv64Python = Join-Path $RepoRoot ".venv64\Scripts\python.exe"
$Venv32Python = Join-Path $RepoRoot ".venv32\Scripts\python.exe"
$ReqFile = Join-Path $RepoRoot "Software\mcp\requirements.txt"

if (-not $SkipVenv -and -not $Uninstall) {
    if (-not (Test-Path $Venv64Python)) {
        if ($PSCmdlet.ShouldProcess($Venv64Python, "Criar venv x64 e instalar dependencias")) {
            & $Python64 -m venv (Join-Path $RepoRoot ".venv64")
            & $Venv64Python -m pip install --upgrade pip
            & $Venv64Python -m pip install -r $ReqFile
        }
    }
    if ($Python32) {
        if (-not (Test-Path $Venv32Python)) {
            if ($PSCmdlet.ShouldProcess($Venv32Python, "Criar venv x86 (32-bit) para E3DataAccess COM")) {
                & $Python32 -m venv (Join-Path $RepoRoot ".venv32")
                & $Venv32Python -m pip install --upgrade pip
                & $Venv32Python -m pip install -r $ReqFile
            }
        }
    }
}

$EffectiveE3Python = if ($Python32 -and (Test-Path $Venv32Python)) { $Venv32Python } elseif (Test-Path $Venv64Python) { $Venv64Python } else { $Python64 }

# 2. Configuracao por cliente
foreach ($client in $Clients) {
    switch ($client.ToLower()) {
        "codex" {
            Sync-Skills -TargetSkillsRoot (Join-Path $HOME ".codex\skills")
            $tomlPath = Join-Path $HOME ".codex\config.toml"
            $e3Script = (Join-Path $RepoRoot "Software\mcp\e3_live_mcp.py").Replace("\", "/")
            $e3Py = $EffectiveE3Python.Replace("\", "/")
            $block = @"

# BEGIN draft-scada-agent-suite
[mcp_servers.e3_live]
command = "$e3Py"
args = ["$e3Script"]

[mcp_servers.e3_live.env]
E3_MCP_PROFILE = "offline"
E3_MCP_ENABLE_WRITE = "0"

[mcp_servers.control_expert]
command = "uvx"
args = ["--from", "control-expert-mcp==0.9.1", "control-expert-mcp"]

[mcp_servers.control_expert.env]
CE_MCP_ENABLE_ONLINE = "0"
# END draft-scada-agent-suite
"@
            if (Test-Path $tomlPath) {
                Backup-IfExists -FilePath $tomlPath
                $content = Get-Content -Path $tomlPath -Raw -Encoding UTF8
                $cleaned = [regex]::Replace($content, "(?s)\r?\n?# BEGIN draft-scada-agent-suite.*?# END draft-scada-agent-suite\r?\n?", "")
                $newContent = if ($Uninstall) { $cleaned } else { $cleaned.TrimEnd() + "`r`n" + $block }
                if ($PSCmdlet.ShouldProcess($tomlPath, "Atualizar bloco MCP no Codex config.toml")) {
                    Set-Content -Path $tomlPath -Value $newContent -Encoding UTF8
                }
            } elseif (-not $Uninstall) {
                if ($PSCmdlet.ShouldProcess($tomlPath, "Criar Codex config.toml")) {
                    New-Item -ItemType Directory -Path (Split-Path $tomlPath -Parent) -Force | Out-Null
                    Set-Content -Path $tomlPath -Value $block.TrimStart() -Encoding UTF8
                }
            }
        }
        "claude" {
            Sync-Skills -TargetSkillsRoot (Join-Path $HOME ".claude\skills")
            Merge-JsonMcp -TargetPath (Join-Path $RepoRoot ".mcp.json") -E3PythonExe $EffectiveE3Python
        }
        "qwen" {
            Sync-Skills -TargetSkillsRoot (Join-Path $HOME ".qwen\skills")
            Merge-JsonMcp -TargetPath (Join-Path $HOME ".qwen\settings.json") -E3PythonExe $EffectiveE3Python -EnsureAgentsContext $true
        }
        "antigravity" {
            Sync-Skills -TargetSkillsRoot (Join-Path $HOME ".gemini\antigravity\skills")
            Merge-JsonMcp -TargetPath (Join-Path $HOME ".gemini\config\mcp_config.json") -E3PythonExe $EffectiveE3Python
        }
        default {
            Write-Warning "Cliente desconhecido ignorado: $client"
        }
    }
}

Write-Host "Concluido (WhatIf=$($WhatIfPreference)). Perfil padrao dos MCPs: offline / read-only." -ForegroundColor Green
