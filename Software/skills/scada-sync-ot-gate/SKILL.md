---
name: scada-sync-ot-gate
description: "Sincroniza CLP EcoStruxure Control Expert com SCADA Elipse E3 a partir de Software/sync/tags_canonical.yaml (fonte unica), gera .XSY/CSV/VBS e aplica o gate OT de seguranca (backup datado, perfis offline/simulador/bancada, CE_MCP_ENABLE_ONLINE=0, E3_MCP_ENABLE_WRITE=0, HITL/MOC)."
---

# Skill `scada-sync-ot-gate` — Sincronismo CLP <-> SCADA e Gate OT

## Quando usar

- Geração de artefatos de sincronismo a partir de `Software/sync/tags_canonical.yaml`.
- Detecção de drift (`sync_tags.py --check`) e colisões de endereços `%M`/`%MW`.

## Regras de operação ao vivo (comuns às skills deste repositório)

1. **Backup antes de editar:** antes de alterar projeto Control Expert ou Elipse E3, crie cópia datada (`AAAA-MM-DD_HHMMSS`) fora do Git (via `e3_backup_project(project_dir, backup_root)`).
2. **COM single-threaded:** `PSBroker` (Control Expert) e `E3DataAccess` (Elipse E3, 32-bit) não recebem chamadas concorrentes; criação e uso do objeto ocorrem na mesma thread serializada.
3. **Produção bloqueada por padrão:** `CE_MCP_ENABLE_ONLINE=0` e `E3_MCP_ENABLE_WRITE=0`.
4. **Limites do Elipse E3:** o CSV do E3Studio não transporta scripts; `Screen.AddObject` roda **dentro** do E3 (nunca via `cscript.exe`); `.vbs` exportados usam encoding `CP1252`.
5. **Escrita no E3:** exige `E3_MCP_ENABLE_WRITE=1`, `approval_token` válido, allowlist, checagem de tipo/faixa e limite de frequência; **sem retry automático** após timeout.
6. **UIA gated:** automação de UI (`pywinauto`) apenas com plano aprovado + MOC.
7. **Zero retry** após timeout.

## Sincronismo (`Software/sync/sync_tags.py`)

- Fonte única de verdade: `Software/sync/tags_canonical.yaml`.
- Gera `.XSY` (Control Expert) e CSV/VBS (Elipse E3).
- Detecta colisões `%MW`/`%M` considerando largura de tipos (`REAL`/`DINT` = 2 words; ordem de words **low word first**).
- Valida offsets Modbus (`%MW0` ↔ `40001`).
- `sync_tags.py --check` detecta drift.

## Gate de segurança OT (antes de qualquer geração/escrita)

1. Perfil ativo confirmado via `e3_status()`.
2. Backup datado (`AAAA-MM-DD_HHMMSS`) criado.
3. `CE_MCP_ENABLE_ONLINE=0` e `E3_MCP_ENABLE_WRITE=0` (produção bloqueada por padrão).
4. Escrita E3 com `E3_MCP_ENABLE_WRITE=1`, `approval_token`, allowlist e checagem de tipo/faixa.
5. HITL/MOC para qualquer operação em bancada.

## Tools do servidor `e3-live` (contrato congelado — `Software/mcp/TOOLS_CONTRACT.md`)

1. `e3_status()` — retorna perfil ativo (`offline` / `simulador` / `bancada`), modo COM/SQLite, estado de conexão e flags de segurança.
2. `e3_backup_project(project_dir, backup_root)` — cria cópia datada (`AAAA-MM-DD_HHMMSS`) da pasta do projeto E3 antes de qualquer edição.
3. `e3_inspect_exports(exports_dir)` — lista e valida arquivos `.vbs` (verificando encoding `CP1252`) e `.csv` exportados do E3Studio.
4. `e3_read_tag(tag_path)` — lê valor, qualidade e timestamp de uma tag no `E3Server` (via fila COM na mesma thread) ou no modo simulado.
5. `e3_write_tag(tag_path, value, approval_token)` — escreve tag apenas se `E3_MCP_ENABLE_WRITE=1`, `approval_token` válido para a sessão/alvo, e tag na allowlist com checagem de tipo/faixa.
6. `e3_query_history(query_name, limit=100)` — executa consulta **somente leitura** predefinida (nunca SQL arbitrário) no banco histórico (`E3Storage` / SQLite de demonstração).
7. `e3_launch_or_attach_studio(domain_or_prj_path)` — abre o `E3Studio.exe` (ou verifica janela já aberta) em modo controlado, sem cliques automáticos de UI.

## Proibições

- **Proibido** gerar CSV duplicado de tags (fonte única é `tags_canonical.yaml`).
- **Proibido** escrita em tags fora da allowlist, sem aprovação ou sem `E3_MCP_ENABLE_WRITE=1`.
- **Proibido** `RUN`/`STOP`, *force*, alteração online, download em CLP físico, reconhecimento de alarmes e automação de UI sem plano aprovado + MOC.
