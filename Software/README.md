# Software — Agentes, Skills, MCPs, Sync e Exemplos Elipse E3

Este diretório concentra toda a camada de automação agêntica e os exemplos do **Elipse E3**.

## Componentes

| Subpasta / Arquivo | Descrição |
| :--- | :--- |
| `agents/` | Papéis especializados: [clp-engineer.md](agents/clp-engineer.md), [scada-e3-engineer.md](agents/scada-e3-engineer.md), [ot-security-reviewer.md](agents/ot-security-reviewer.md) |
| `skills/` | Skills universais (`SKILL.md`) compatíveis com Codex, Antigravity, Claude Code e Qwen Code: `milpatec-control-expert`, `milpatec-elipse-e3`, `scada-sync-ot-gate` |
| `mcp/` | Servidor FastMCP [e3_live_mcp.py](mcp/e3_live_mcp.py), contrato [TOOLS_CONTRACT.md](mcp/TOOLS_CONTRACT.md), templates em `mcp/templates/` e 47 testes em [test_e3_live_mcp.py](mcp/test_e3_live_mcp.py) |
| `sync/` | Fonte única [tags_canonical.yaml](sync/tags_canonical.yaml), sincronizador [sync_tags.py](sync/sync_tags.py), artefatos gerados em `sync/generated/` e 31 testes em [test_sync_tags.py](sync/test_sync_tags.py) |
| `install.ps1` | Instalador idempotente para `.venv64`/`.venv32`, skills e merge MCP nos 4 clientes |

## Exemplos Elipse E3
1. **[01-elipse-e3-faceplate-bomba](examples/01-elipse-e3-faceplate-bomba/README.md):** scripts VBScript (`CP1252`) com comando, retorno, qualidade ruim, rejeição pelo CLP e gerador `Screen.AddObject` para execução dentro do E3 (integrado ao `tags_e3.csv` gerado pelo `sync_tags.py`).
2. **[02-elipse-e3-diagnostico-readonly](examples/02-elipse-e3-diagnostico-readonly/README.md):** diagnóstico read-only usando fixture SQL textual (`sample_e3_hist.sql` → SQLite efêmero em memória com `PRAGMA query_only = ON`) e modo opcional Modbus/E3DataAccess.
