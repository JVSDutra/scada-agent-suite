# Software — Agentes, Skills, MCPs, Sync e Exemplos Elipse E3

Este diretório concentra toda a camada de automação agêntica e os exemplos do **Elipse E3**.

## Componentes

| Subpasta / Arquivo | Descrição |
| :--- | :--- |
| `agents/` | Papéis especializados: [clp-engineer.md](agents/clp-engineer.md), [scada-e3-engineer.md](agents/scada-e3-engineer.md), [ot-security-reviewer.md](agents/ot-security-reviewer.md) |
| `skills/` | Skills universais (`SKILL.md`) compatíveis com Codex, Antigravity, Claude Code e Qwen Code: `milpatec-control-expert`, `milpatec-elipse-e3`, `scada-sync-ot-gate` |
| `mcp/` | Servidor MCPServer [e3_live_mcp.py](mcp/e3_live_mcp.py), contrato [TOOLS_CONTRACT.md](mcp/TOOLS_CONTRACT.md), templates em `mcp/templates/` e testes em [test_e3_live_mcp.py](mcp/test_e3_live_mcp.py) |
| `sync/` | Fonte única [tags_canonical.yaml](sync/tags_canonical.yaml), sincronizador [sync_tags.py](sync/sync_tags.py), artefatos gerados em `sync/generated/` e testes em [test_sync_tags.py](sync/test_sync_tags.py) |
| `install.ps1` | Instalador idempotente para `.venv64`/`.venv32`, skills e merge MCP nos 4 clientes |

## Exemplos Elipse E3

- [E3-01 — Faceplate da bomba](examples/01-elipse-e3-faceplate-bomba/README.md): demonstração local e integração Modbus com o simulador CE, incluindo comandos, estados e reset. A integração deve usar Driver1 configurado exclusivamente no alvo local.
- [E3-02 — Diagnóstico](examples/02-elipse-e3-diagnostico-readonly/README.md): histórico SQLite demonstrativo, banco existente somente leitura e Modbus ao vivo. O CLI não implementa E3DataAccess; o servidor MCP possui o caminho COM separado.

- [E3-03 — Dashboard da bomba e tanque PID](examples/03-elipse-e3-dashboard-supervisorio/README.md): artefatos offline; aplicação completa no Viewer pendente.

[Voltar ao catálogo](../README.md)
