# `scada-agent-suite` — Automação Agêntica para Control Expert + Elipse E3

[Aplicação verificada em 07/12/2026: resultados, prints, vídeos locais e limites](Docs/APLICACAO_2026-12-07.md).

Suíte multiagente, skills (`SKILL.md`), servidores/configurações MCP e sincronizador de tags no padrão oficial da **MilpaTec** (`Hardware/`, `Firmware/`, `Software/`, `Docs/`) para operar **Schneider Electric EcoStruxure Control Expert** (CLPs Modicon) e **Elipse E3** (SCADA) com segurança OT.

> **Status (`draft-`):** repositório em revisão inicial. **Nunca** execute download automático para CLP físico de produção nem remova o prefixo `draft-` sem revisão registrada.

---

## O que FAZ (v0.1.0)
- **Operação ao vivo no Control Expert:** integra o `control-expert-mcp` (v0.9.1) via COM/UDE (`PSBroker`) para abrir/anexar ao aplicativo, editar seções ST/LD/FBD/SFC/IL, variáveis/DDTs/DFBs, compilar e testar no **Simulador PLC (`127.0.0.1:502`)** com `CE_MCP_ENABLE_ONLINE=0` por padrão.
- **Operação ao vivo no Elipse E3:**
  - **Runtime (`E3Server`):** servidor FastMCP [e3_live_mcp.py](Software/mcp/e3_live_mcp.py) com fila COM dedicada na mesma thread para `E3DataAccess` (32-bit, *read-only* por padrão; escrita atrás de `E3_MCP_ENABLE_WRITE=1`, `approval_token`, allowlist e checagem de tipo/faixa) + consultas SQL somente leitura predefinidas.
  - **Engenharia (`E3Studio`):** backup datado antes de editar, abertura/anexo ao `E3Studio.exe`, inspeção e geração de scripts `.vbs` (`CP1252`), CSVs de propriedades/associações e scripts `Screen.AddObject` para execução dentro do E3.
- **Sincronismo CLP ↔ SCADA (`Software/sync/sync_tags.py`):** fonte única de verdade (`tags_canonical.yaml`) com validação de colisões `%M`/`%MW` (considerando 2 words para `REAL`/`DINT`), geração de `tags.xsy`, `tags_e3.csv`, `import_tags.vbs` (`CP1252`) e detecção de drift (`--check`).
- **Compatibilidade multi-cliente:** funciona em **Codex, Antigravity, Claude Code e Qwen Code** via [Software/install.ps1](Software/install.ps1) (merge idempotente com backup prévio).
- **4 exemplos práticos:** 2 para Control Expert + 2 para Elipse E3.

## O que NÃO FAZ
- **Não** faz download automático para CLP físico em produção (exige aprovação humana + MOC).
- **Não** edita arquivos binários proprietários (`.stu`, `.sta`, `.dom`, `.prj`, `.lib`) por engenharia reversa.
- **Não** importa scripts via CSV no E3Studio (CSV do E3 transporta apenas propriedades/associações; scripts vão em `.vbs`).
- **Não** executa `Screen.AddObject` fora do E3 (`cscript.exe` não possui `Screen`/`Application`).
- **Não** inclui binários pesados, instaladores, licenças ou hardkeys.

## O que É PLANEJADO FAZER (Roadmap)
- **v0.2.0:** fluxos UIA *gated* no E3Studio + tags simbólicas OFS/OPC UA no `sync_tags.py`.
- **v0.3.0:** runner CI Windows (self-hosted licenciado) com lint ST + diff `.XEF`/`.XSY` + regressão no Simulador CE.
- **v0.4.0:** diagnóstico ISA 18.2 completo (`E3Alarm`/EAM) + ponte opcional read-only para EPM (`EPMWebapi`).

Veja detalhes completos em [Docs/O_QUE_FAZ_NAO_FAZ_ROADMAP.md](Docs/O_QUE_FAZ_NAO_FAZ_ROADMAP.md).

---

## Instalação Rápida (Quickstart)

```powershell
# 1. Simular instalação nos 4 clientes (Codex, Antigravity, Claude Code e Qwen Code)
.\Software\install.ps1 -WhatIf

# 2. Instalar (cria .venv64, instala skills e faz merge seguro dos MCPs com backup)
.\Software\install.ps1 -Clients codex,antigravity,claude,qwen

# (Opcional) Para E3DataAccess COM ao vivo em bancada, informe também um Python 32-bit:
.\Software\install.ps1 -Python32 "C:\Python312-32\python.exe" -Clients codex,claude
```

Tutorial completo e smoke tests por cliente: **[Docs/INSTALACAO_E_USO.md](Docs/INSTALACAO_E_USO.md)**.

---

## Estrutura do Repositório e Exemplos

| Pasta | Conteúdo |
| :--- | :--- |
| [Hardware/](Hardware/README.md) | Topologia de referência, perfis OT e tabela de mapeamento `%M`/`%MW` ↔ Modbus TCP |
| [Firmware/](Firmware/README.md) | Padrões IEC 61131-3 e **2 exemplos Control Expert**: [01 Bomba](Firmware/examples/01-bomba-partida-intertravamento/README.md) e [02 Tanque PID](Firmware/examples/02-tanque-nivel-pid-alarme/README.md) |
| [Software/](Software/README.md) | Agentes, skills, MCP `e3-live`, `sync_tags.py`, `install.ps1` e **2 exemplos Elipse E3**: [01 Faceplate Bomba](Software/examples/01-elipse-e3-faceplate-bomba/README.md) e [02 Diagnóstico Read-Only](Software/examples/02-elipse-e3-diagnostico-readonly/README.md) |
| [Docs/](Docs/README.md) | [Instalação e Uso](Docs/INSTALACAO_E_USO.md), [Escopo/Roadmap](Docs/O_QUE_FAZ_NAO_FAZ_ROADMAP.md), [Segurança OT](Docs/SEGURANCA_OT.md), [Arquitetura Multiagente](Docs/ARQUITETURA_MULTIAGENTE.md) |
