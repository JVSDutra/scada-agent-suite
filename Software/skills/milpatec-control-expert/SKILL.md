---
name: milpatec-control-expert
description: "Opera o EcoStruxure Control Expert (CLP Modicon) no Windows 11 — engenharia offline (.XEF/.XSY/.XHW/.XDD/.XDB), Simulador PLC via Modbus TCP (127.0.0.1:502) e bancada — com backup datado, CE_MCP_ENABLE_ONLINE=0, HITL/MOC e sem download em CLP fisico sem aprovacao. Cobre ST, LD, FBD, SFC, IL, DDTs e DFBs."
---

# Skill `milpatec-control-expert` — Control Expert

## Quando usar

- Geração ou revisão de lógica **IEC 61131-3** (ST, LD, FBD, SFC, IL), **DDTs** e **DFBs** no **EcoStruxure Control Expert**.
- *Build* e testes no **Simulador PLC** (`127.0.0.1:502`) ou em **bancada** isolada.
- Sincronismo entre CLP e SCADA via `Software/sync/tags_canonical.yaml`.

## Integração com o servidor E3

As ferramentas abaixo são do Elipse E3, não fazem engenharia no Control Expert.
Para o CE, descobrir as ferramentas da versão instalada de `control-expert-mcp`;
não substituir chamadas CE por `e3_*`. O adaptador local
`Software/mcp/ce_simulator_session.py` adiciona `select_simulator_build`.

1. `e3_status()` — retorna perfil ativo (`offline` / `simulador` / `bancada`), modo COM/SQLite, estado de conexão e flags de segurança.
2. `e3_backup_project(project_dir, backup_root)` — cria cópia datada (`AAAA-MM-DD_HHMMSS`) da pasta do projeto E3 antes de qualquer edição.
3. `e3_inspect_exports(exports_dir)` — lista e valida arquivos `.vbs` (verificando encoding `CP1252`) e `.csv` exportados do E3Studio.
4. `e3_read_tag(tag_path)` — lê valor, qualidade e timestamp de uma tag no `E3Server` (via fila COM na mesma thread) ou no modo simulado.
5. `e3_write_tag(tag_path, value, approval_token)` — escreve tag apenas se `E3_MCP_ENABLE_WRITE=1`, `approval_token` válido para a sessão/alvo, e tag na allowlist com checagem de tipo/faixa.
6. `e3_query_history(query_name, limit=100)` — executa consulta **somente leitura** predefinida (nunca SQL arbitrário) no banco histórico (`E3Storage` / SQLite de demonstração).
7. `e3_launch_or_attach_studio(domain_or_prj_path)` — abre o `E3Studio.exe` (ou verifica janela já aberta) em modo controlado, sem cliques automáticos de UI.

## Operação ao Vivo (regras comuns às skills deste repositório)

1. **Backup antes de editar:** antes de alterar projeto Control Expert ou Elipse E3, crie cópia datada (`AAAA-MM-DD_HHMMSS`) fora do Git (via `e3_backup_project(project_dir, backup_root)`). **Nunca** salvar sobre o original sem confirmação do operador.
2. **COM single-threaded:** `PSBroker` (Control Expert) e `E3DataAccess` (Elipse E3, 32-bit) não recebem chamadas concorrentes; criação e uso do objeto ocorrem na mesma thread serializada.
3. **Produção bloqueada por padrão:** `CE_MCP_ENABLE_ONLINE=0` e `E3_MCP_ENABLE_WRITE=0`.
4. **Limites do Elipse E3:** o CSV do E3Studio não transporta scripts; `Screen.AddObject` roda **dentro** do E3 (nunca via `cscript.exe`); `.vbs` exportados usam encoding `CP1252`.
5. **Escrita no E3:** exige `E3_MCP_ENABLE_WRITE=1`, `approval_token` válido, allowlist, checagem de tipo/faixa e limite de frequência; **sem retry automático** após timeout.
6. **UIA gated:** automação de UI (`pywinauto`) apenas com plano aprovado + MOC.
7. **Zero retry** após timeout.

## Fluxo

1. Confirmar perfil (`offline` padrão; `simulador`; `bancada`).
2. Criar backup datado antes de qualquer edição.
3. Gerar/editar lógica offline ou usar as ferramentas CE da versão instalada.
4. *Build* e testes no Simulador PLC.
5. Sincronizar via `Software/sync/sync_tags.py` a partir de `Software/sync/tags_canonical.yaml`.

## Lições verificadas em 07/12/2026 e revisadas em 08/12/2026

- Ler `Docs/LICOES_CE_E3.md` antes da aplicação ao vivo.
- Selecionar explicitamente o alvo simulador antes do build, usando a API COM
  tipada do adaptador. Conferir RUN/EQUAL após transferência, sem assumir que
  escolher o endereço de conexão também selecionou o alvo de compilação.
- O DFB do tanque exige MAST periódica de 100 ms, uma chamada por scan.
  A especificação `.st` inteira não é uma seção importável nem um XDB.
- Usar `gerar_importacao_ce.py` com XEF exportado da bomba; preservar
  `PositionPin` no DFB, `DDTSource` no DDT e a ordem dos elementos XEF.
- Testes Python não compilam ST. Distinguir teste offline, build e ensaio no CE;
  comparar resultados por leitura Modbus independente, low-word-first/base 0.

## Exemplos canônicos

- `Software/examples/01-elipse-e3-faceplate-bomba/` — contraparte E3 do Exemplo 01 (Bomba 01); lado CLP em `Firmware/` (Agente 1).

## Proibições

- **Proibido** download em CLP físico sem aprovação explícita + MOC.
- **Proibido** `RUN`/`STOP`, *force*, alteração online, reconhecimento de alarmes, escrita fora allowlist e automação de UI sem plano aprovado.
- **Proibido** editar arquivos binários proprietários (`.stu`, `.sta`, `.dom`, `.prj`, `.lib`) por engenharia reversa.
