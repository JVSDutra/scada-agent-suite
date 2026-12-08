---
name: milpatec-elipse-e3
description: "Opera o Elipse E3 (E3Studio, E3Server, E3Viewer) no Windows — scripts VBScript de exportacao (CP1252), CSV de telas, objetos faceplate via Screen.AddObject dentro do contexto do E3, leitura de tags e historico SQL somente leitura — com backup datado, CE_MCP_ENABLE_ONLINE=0, E3_MCP_ENABLE_WRITE=0 e UIA gated."
---

# Skill `milpatec-elipse-e3` — Elipse E3

## Quando usar

- Geração/revisão de scripts `.vbs` exportados do **E3Studio** (documentação de scripts, objetos faceplate).
- Geração de CSV de telas/associações e de objetos via `Screen.AddObject`.
- Leitura de tags e diagnóstico de histórico via `e3_live_mcp.py`.

## Tools do servidor `e3-live` (contrato congelado — `Software/mcp/TOOLS_CONTRACT.md`)

1. `e3_status()` — retorna perfil ativo (`offline` / `simulador` / `bancada`), modo COM/SQLite, estado de conexão e flags de segurança.
2. `e3_backup_project(project_dir, backup_root)` — cria cópia datada (`AAAA-MM-DD_HHMMSS`) da pasta do projeto E3 antes de qualquer edição.
3. `e3_inspect_exports(exports_dir)` — lista e valida arquivos `.vbs` (verificando encoding `CP1252`) e `.csv` exportados do E3Studio.
4. `e3_read_tag(tag_path)` — lê valor, qualidade e timestamp de uma tag no `E3Server` (via fila COM na mesma thread) ou no modo simulado.
5. `e3_write_tag(tag_path, value, approval_token)` — escreve tag apenas se `E3_MCP_ENABLE_WRITE=1`, `approval_token` válido para a sessão/alvo, e tag na allowlist com checagem de tipo/faixa.
6. `e3_query_history(query_name, limit=100)` — executa consulta **somente leitura** predefinida (nunca SQL arbitrário) no banco histórico (`E3Storage` / SQLite de demonstração).
7. `e3_launch_or_attach_studio(domain_or_prj_path)` — abre o `E3Studio.exe` (ou verifica janela já aberta) em modo controlado, sem cliques automáticos de UI.

## Operação ao Vivo (regras comuns às skills deste repositório)

1. **Backup antes de editar:** antes de alterar projeto Control Expert ou Elipse E3, crie cópia datada (`AAAA-MM-DD_HHMMSS`) fora do Git (via `e3_backup_project(project_dir, backup_root)`).
2. **COM single-threaded:** `PSBroker` (Control Expert) e `E3DataAccess` (Elipse E3, 32-bit) não recebem chamadas concorrentes; criação e uso do objeto ocorrem na mesma thread serializada.
3. **Produção bloqueada por padrão:** `CE_MCP_ENABLE_ONLINE=0` e `E3_MCP_ENABLE_WRITE=0`.
4. **Limites do Elipse E3:** o CSV do E3Studio não transporta scripts; `Screen.AddObject` roda **dentro** do E3 (nunca via `cscript.exe`); `.vbs` exportados usam encoding `CP1252`.
5. **Escrita no E3:** exige `E3_MCP_ENABLE_WRITE=1`, `approval_token` válido, allowlist, checagem de tipo/faixa e limite de frequência; **sem retry automático** após timeout.
6. **UIA gated:** automação de UI (`pywinauto`) apenas com plano aprovado + MOC.
7. **Zero retry** após timeout.

## Fluxo

1. Abrir/anexar ao `E3Studio.exe` via `e3_launch_or_attach_studio` (modo controlado).
2. Backup datado antes de editar.
3. Gerar `.vbs` via `Screen.AddObject` **dentro do contexto do E3** (E3Studio/E3Viewer) — nunca via `cscript.exe`.
4. Validar exports via `e3_inspect_exports` (encoding `CP1252`).
5. Diagnosticar via `e3_read_tag` e `e3_query_history` (somente leitura).
6. Escrita no E3 via `e3_write_tag` (com `E3_MCP_ENABLE_WRITE`, allowlist, tipo/faixa e `approval_token`).

## Lições verificadas em 07/12/2026 e revisadas em 08/12/2026

- Ler `Docs/LICOES_CE_E3.md` antes de retomar aplicação ao vivo.
- No Demo, usar `Dashboard_SCADA`: `Dashboard01` já pertence a um DataServer.
  Alinhar o nome da tela com a tela inicial do Viewer e verificar o domínio.
- Colar somente o corpo dos scripts CP1252 no evento criado pelo Studio.
  Compilar com F7 não comprova execução do Viewer ou das propriedades gráficas.
- Redescobrir janela/desktop/foco. Grid BCGP pode ignorar teclado sintético;
  conferir cada edição e usar o Organizer quando necessário. GUI sequencial.
- Validar aliases existentes antes de reutilizá-los. A configuração do Driver1
  deve apontar para `127.0.0.1:502`; a trava do MCP Python não protege o driver.
- Conferir comandos por cliente Modbus independente. Soltar comandos mantidos
  deve continuar possível após falha; reset nunca inicia a bomba.

## Exemplos canônicos

- `Software/examples/01-elipse-e3-faceplate-bomba/` — faceplate da Bomba 01: `XcBomba_scripts.vbs`, `gerar_objetos_e3.vbs` e `test_bomba_e3_artifacts.py`.
- `Software/examples/02-elipse-e3-diagnostico-readonly/` — fixture `sample_e3_hist.sql` + `run_diagnostico.py`.

## Proibições

- **Proibido** importar scripts via CSV no E3Studio (o CSV não transporta scripts).
- **Proibido** executar `Screen.AddObject` fora do E3 (via `cscript.exe`).
- **Proibido** automação de UI sem plano aprovado + MOC.
- **Proibido** escrita em tags fora da allowlist, sem `E3_MCP_ENABLE_WRITE=1` ou sem `approval_token`.
