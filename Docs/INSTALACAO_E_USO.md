# Tutorial de Instalação e Uso (`scada-agent-suite`)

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
cd C:\CAMINHO_DO_CLONE\scada-agent-suite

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
| **Codex** | `~/.codex/skills/` | `~/.codex/config.toml` (bloco `# BEGIN scada-agent-suite`) |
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

`import_tags.vbs` é um template de metadados: requer uma implementação local
de `CreateTag` e configuração de `ParamDevice`/`ParamItem`. Não é um importador
autônomo do driver. Para o fluxo validado de criação de IOTags, siga o exemplo
de integração E3↔CE. Antes de operar os aplicativos, leia as
[lições de operação](LICOES_CE_E3.md).

### Cenário B — Operar o Control Expert ao Vivo (Engenharia + Simulador)
1. Abra uma cópia de trabalho do projeto no Control Expert (ou peça ao agente para criar backup datado antes).
2. Peça ao agente (skill `milpatec-control-expert`): *"Carregue `Firmware/examples/01-bomba-partida-intertravamento/bomba_control.st` no projeto de teste, faça o build e valide no Simulador PLC"*.
3. Confirme que `CE_MCP_ENABLE_ONLINE=0` permanece ativo para impedir download acidental em CLP físico.

### Cenário C — Operar o Elipse E3 ao Vivo (Runtime + Engenharia)
1. **Runtime (`E3Server` / Histórico):** peça ao agente (skill `milpatec-elipse-e3`): *"Use `e3_status` e `e3_query_history` para diagnosticar os últimos alarmes críticos"*.
2. **Engenharia (`E3Studio`):** peça para rodar `e3_backup_project` antes de qualquer alteração, revisar/gerar `.vbs` (`CP1252`) ou CSVs e, se precisar importar no `E3Studio`, siga o fluxo manual/gated descrito em [Software/examples/01-elipse-e3-faceplate-bomba/README.md](../Software/examples/01-elipse-e3-faceplate-bomba/README.md).


---

## 5. Como Instalar o EcoStruxure Control Expert (Trial 30 Dias) e Simular os Exemplos

Se o **EcoStruxure Control Expert** ainda não estiver instalado na máquina, há duas formas práticas de testar os exemplos de CLP:

### Opção A — Software Oficial Schneider (Trial Gratuito de 30 Dias com Simulador PLC)
1. **Download da mídia oficial (`.iso`):** acesse a página oficial do [EcoStruxure Control Expert](https://www.se.com/us/en/product-range/548-ecostruxure-control-expert-%28unity-pro%29/) no portal da Schneider Electric (requer conta gratuita) e baixe a versão mais recente (ex.: V15.3 / V16.x).
2. **Dica importante de instalação (VM):** se a máquina já tiver *Unity Pro* antigo, instale o Control Expert dentro de uma **VM Windows** limpa para evitar conflito de licenças.
3. **Ativação automática do Trial:** na primeira abertura, o *Schneider Electric License Manager* ativa automaticamente uma **licença de avaliação de 30 dias** com recursos completos (incluindo o **PLC Simulator**).
4. **Como simular os Exemplos 01 e 02 no próprio software:**
   - Crie um projeto para **Modicon M340 (`BMX P34 2020`)** com task **MAST periódica de 100 ms**.
   - Importe `Software\sync\generated\tags.xsy` (tabela de variáveis/símbolos).
   - Copie o código de `Firmware\examples\01-bomba-partida-intertravamento\bomba_control.st` (ou crie o DFB `TANQUE_PID` de `02-tanque-nivel-pid-alarme\tanque_dfb.st`).
   - Em *PLC → Set Address*, selecione **Simulator** (`127.0.0.1`), faça **Build Changes / Rebuild All**, conecte (*Connect*), transfira (*Transfer Project to PLC*) e coloque o simulador em **RUN**.
   - Rode a suíte contra o simulador real:
     ```powershell
     python -m pytest -q Firmware/examples/01-bomba-partida-intertravamento --ce-sim
     ```

### Opção B — Sem Licença / Gratuito Indefinidamente (Simulação Comportamental ou OpenPLC/CODESYS)
- **Neste repositório (imediato, zero instalação Schneider):** rode `python -m pytest Firmware Software` — valida a lógica comportamental, o modelo dinâmico do tanque, os registradores Modbus (`pymodbus`) e o sincronismo `.xsy`/`.csv`/`.vbs`.
- **Alternativa IEC 61131-3 gratuita:** caso queira compilar ST em um runtime gratuito após expirar o trial de 30 dias, use **OpenPLC Editor + OpenPLC Runtime** ou **CODESYS V3.5 (Control Win V3)** para validar a lógica ST/PID antes de levar ao Control Expert do cliente.
