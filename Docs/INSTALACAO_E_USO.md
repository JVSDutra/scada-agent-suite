# Tutorial de Instalação e Uso (`draft-scada-agent-suite`)

Este guia cobre a instalação no **Windows 10/11**, a distinção entre o que roda **em qualquer máquina (CI/offline)** e o que exige **estação licenciada (Control Expert / Elipse E3)**, e como validar os 4 clientes (**Codex, Antigravity, Claude Code e Qwen Code**).

---

## 1. Pré-requisitos

### Para uso Offline, Sync e Testes Automatizados (qualquer Windows)
- **Python 3.10+ (64-bit)** no PATH.
- **Git** e **PowerShell 5.1+**.
- *(Opcional)* `uv` / `uvx` para executar `control-expert-mcp==0.9.1`.

### Adicional para Operação ao Vivo em Bancada
- **EcoStruxure Control Expert (14.0 a 16.4)** instalado e licenciado no Windows (com Simulador PLC habilitado para testes em `127.0.0.1:502`).
- **Elipse E3 (v4.5.199+ recomendada para `E3DataAccess` sem consumo de licença de Viewer; v6.6+ 64-bit para Servidor OPC UA)**.
- **Python 32-bit (x86)** dedicado caso vá usar `E3DataAccess` (COM *in-process* de 32 bits não carrega em Python x64).

---

## 2. Instalação Automatizada (`Software/install.ps1`)

O instalador faz **backup prévio** e **merge idempotente** (nunca sobrescreve suas configurações existentes):

```powershell
cd C:\Users\joaov\Agentes\MilpaTec\repos\draft-scada-agent-suite

# 1. Visualizar o que será alterado sem gravar nada (dry-run)
powershell -ExecutionPolicy Bypass -File .\Software\install.ps1 -WhatIf

# 2. Instalar venv x64, skills e configs MCP nos 4 clientes
powershell -ExecutionPolicy Bypass -File .\Software\install.ps1 -Clients codex,antigravity,claude,qwen

# 3. (Opcional - Bancada E3DataAccess) Criar também .venv32 para o servidor e3-live
powershell -ExecutionPolicy Bypass -File .\Software\install.ps1 -Python32 "C:\Python312-32\python.exe" -Clients codex,antigravity,claude,qwen

# Desinstalar / reverter blocos MCP e skills deste repo
powershell -ExecutionPolicy Bypass -File .\Software\install.ps1 -Uninstall
```

### O que o `install.ps1` configura em cada cliente
| Cliente | Skills instaladas em | Configuração MCP (merge com backup) |
| :--- | :--- | :--- |
| **Codex** | `~/.codex/skills/` | `~/.codex/config.toml` (bloco `# BEGIN draft-scada-agent-suite`) |
| **Claude Code** | `~/.claude/skills/` | `.mcp.json` na raiz do repositório (+ `CLAUDE.md` com `@AGENTS.md`) |
| **Qwen Code** | `~/.qwen/skills/` | `~/.qwen/settings.json` (`mcpServers` + `context.fileName` com `AGENTS.md`) |
| **Antigravity** | `~/.gemini/antigravity/skills/` | `~/.gemini/config/mcp_config.json` *(confirme na versão local do IDE se o leitor MCP aponta para este caminho)* |

---

## 3. Smoke Test nos 4 Clientes

1. **Codex / Claude Code / Qwen Code:** abra o cliente na pasta do repositório e execute `/mcp` para confirmar que `e3-live` (e `control-expert`, se `uvx` estiver disponível) aparecem conectados.
2. **Antigravity:** verifique no painel de MCPs/skills se as 3 skills (`milpatec-control-expert`, `milpatec-elipse-e3`, `scada-sync-ot-gate`) e o servidor `e3-live` foram carregados.
3. **Teste de linha de comando (sem software comercial):**
   ```powershell
   # Sincronizador de tags e detecção de drift
   .\.venv64\Scripts\python.exe .\Software\sync\sync_tags.py --check

   # Suíte completa de testes
   .\.venv64\Scripts\python.exe -m pytest Firmware Software\mcp Software\sync Software\examples
   ```

---

## 4. Como Usar no Fluxo do Dia a Dia

### Cenário A — Atualizar tags e gerar artefatos sincronizados (Offline)
1. Edite `Software/sync/tags_canonical.yaml`.
2. Rode `python Software\sync\sync_tags.py` para gerar `Software/sync/generated/tags.xsy` (Control Expert), `tags_e3.csv` e `import_tags.vbs` (Elipse E3).
3. Verifique com `python Software\sync\sync_tags.py --check`.

### Cenário B — Operar o Control Expert ao Vivo (Engenharia + Simulador)
1. Abra uma cópia de trabalho do projeto no Control Expert (ou peça ao agente para criar backup datado antes).
2. Peça ao agente (skill `milpatec-control-expert`): *"Carregue `Firmware/examples/01-bomba-partida-intertravamento/bomba_control.st` no projeto de teste, faça o build e valide no Simulador PLC"*.
3. Confirme que `CE_MCP_ENABLE_ONLINE=0` permanece ativo para impedir download acidental em CLP físico.

### Cenário C — Operar o Elipse E3 ao Vivo (Runtime + Engenharia)
1. **Runtime (`E3Server` / Histórico):** peça ao agente (skill `milpatec-elipse-e3`): *"Use `e3_status` e `e3_query_history` para diagnosticar os últimos alarmes críticos"*.
2. **Engenharia (`E3Studio`):** peça para rodar `e3_backup_project` antes de qualquer alteração, revisar/gerar `.vbs` (`CP1252`) ou CSVs e, se precisar importar no `E3Studio`, siga o fluxo manual/gated descrito em [Software/examples/01-elipse-e3-faceplate-bomba/README.md](../Software/examples/01-elipse-e3-faceplate-bomba/README.md).
