# Escopo: O que Faz, O que Não Faz e Roadmap

## 1. O que FAZ (v0.1.0)
- **Operação ao vivo no Control Expert (via `control-expert-mcp` v0.9.1):** abre/anexa ao app no Windows licenciado, cria/edita seções ST/LD/FBD/SFC/IL, variáveis/DDTs/DFBs, executa *build* e testa no Simulador PLC (`127.0.0.1:502`), com backup prévio e `CE_MCP_ENABLE_ONLINE=0`.
- **Operação ao vivo no Elipse E3 (`e3_live_mcp.py`):**
  - **Runtime (`E3Server`):** lê/escreve tags via `E3DataAccess` (COM 32-bit em thread única dedicada; escrita atrás de `E3_MCP_ENABLE_WRITE=1`, allowlist, tipo/faixa e `approval_token`) e executa consultas SQL somente leitura predefinidas.
  - **Engenharia (`E3Studio`):** faz backup datado, abre/anexa ao `E3Studio.exe`, inspeciona e gera scripts `.vbs` (`CP1252`), CSVs de propriedades/associações e geradores VBScript (`Screen.AddObject`) para execução dentro do contexto do E3.
- **Sincronismo CLP ↔ SCADA (`Software/sync/sync_tags.py`):** usa `tags_canonical.yaml` como fonte única de verdade, detecta colisões `%M`/`%MW` considerando largura de tipos (`REAL`/`DINT` = 2 words), valida offsets Modbus (`%MW0 ↔ 40001`), gera `.xsy`, `.csv` e `.vbs` com hash SHA-256 e detecta drift via `--check`.
- **Compatibilidade multi-cliente:** funciona em **Codex, Antigravity, Claude Code e Qwen Code** via `Software/install.ps1` (merge idempotente com backup).
- **4 exemplos com resultados e limites documentados:** 2 para Control Expert + 2 para Elipse E3, com suíte `pytest` executável sem hardware físico.
- **Dashboard E3-03 em desenvolvimento:** scripts e testes offline disponíveis;
  aplicação completa no Viewer pendente. Ver [revisão de 08/12/2026](REVISAO_2026-12-08.md).

## 2. O que NÃO FAZ (Limites Técnicos e de Segurança)
- **Não faz download automático para CLP físico em produção.**
- **Não edita arquivos binários proprietários** (`.stu`, `.sta`, `.dom`, `.prj`, `.lib`) por engenharia reversa.
- **Não importa scripts via CSV no E3Studio** (CSV do E3 transporta apenas propriedades, associações e coleções — scripts vão em `.vbs`/VBScript interno).
- **Não executa `Screen.AddObject` fora do E3** (`cscript.exe` não possui objeto `Screen` ou `Application`).
- **Não cobre tags simbólicas OFS/OPC UA no sincronizador v0.1.0** (foco atual em `%M`/`%MW` Modbus) nem drivers DNP3/IEC 60870-5-104 ou validação de failover *Hot-Standby*.
- **Não envia cliques automáticos de UI (`pywinauto`) sem plano aprovado** pelo operador.

## 3. O que É PLANEJADO FAZER (Roadmap)
| Versão | Entrega Planejada | Critério de Aceite |
| :--- | :--- | :--- |
| **v0.2.0** | Fluxos UIA *gated* no E3Studio para importação assistida de CSV/XControls e suporte a tags simbólicas OFS/OPC UA no `sync_tags.py`. | Teste em bancada com E3Studio abrindo cópia de projeto, importando CSV e verificando persistência após fechar/reabrir. |
| **v0.3.0** | Pipeline CI Windows (self-hosted runner licenciado) com lint ST + diff `.XEF`/`.XSY` + regressão automática no Simulador Control Expert. | Execução automática em PR sem intervenção manual até o gate de aprovação humana (HITL). |
| **v0.4.0** | Diagnóstico ISA 18.2 completo (`E3Alarm` / EAM) + ponte opcional read-only para Elipse Plant Manager (`EPMWebapi`). | Relatórios de chattering/flooding de alarmes validados contra histórico real. |

## Validação registrada

Os resultados atuais estão no [catálogo de exemplos](../README.md) e no [relatório datado](APLICACAO_2026-12-07.md). A integração E3↔simulador da bomba foi exercitada por Modbus; histórico real, perda de comunicação e integração do tanque no E3 permanecem pendentes.

Antes de qualquer bancada física: definir mapa de I/O e proteção das variáveis
internas (R/RW não é ACL Modbus), supervisão de retorno presente com bomba
desligada, tratamento de sensor/dados não finitos, reinício e overrun. O PID
atual exige dados válidos a montante e MAST de 100 ms; não há homologação física.
