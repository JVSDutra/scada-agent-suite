# Contrato Congelado de Tools — `e3_live_mcp.py`

Todos os agentes (MCP, Sync e Skills) devem referenciar exatamente estes nomes de tools para o servidor `e3-live` (`Software/mcp/e3_live_mcp.py`):

1. `e3_status()` — Retorna perfil ativo (`offline` / `simulador` / `bancada`), modo COM/SQLite, estado de conexão e flags de segurança.
2. `e3_backup_project(project_dir, backup_root)` — Cria cópia datada (`AAAA-MM-DD_HHMMSS`) da pasta do projeto E3 antes de qualquer edição.
3. `e3_inspect_exports(exports_dir)` — Lista e valida arquivos `.vbs` (verificando encoding CP1252) e `.csv` exportados do E3Studio.
4. `e3_read_tag(tag_path)` — Lê valor, qualidade e timestamp de uma tag no `E3Server` (via fila COM na mesma thread) ou no modo simulado.
5. `e3_write_tag(tag_path, value, approval_token)` — Escreve tag apenas se `E3_MCP_ENABLE_WRITE=1`, `approval_token` válido para a sessão/alvo, e tag na allowlist com checagem de tipo/faixa.
6. `e3_query_history(query_name, limit=100)` — Executa consulta **somente leitura** predefinida (nunca SQL arbitrário) no banco histórico (`E3Storage` / SQLite de demonstração).
7. `e3_launch_or_attach_studio(domain_or_prj_path)` — Abre o `E3Studio.exe` (ou verifica janela já aberta) em modo controlado, sem cliques automáticos de UI.
