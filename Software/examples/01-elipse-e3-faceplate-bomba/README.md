# Exemplo 01 — Faceplate Elipse E3: Bomba (`Bomba01`)

**Data:** 06/12/2026
**Agente:** OpenCode (`opencode/flint-40b-free`, esforço `medium`) — subagente de implementação do orquestrador T3 (thread `f83ca2eb-8547-4d03-b028-305c1dba2031`).

## Objetivo

Declarar a faceplate da **Bomba 01** no **Elipse E3** (comando de partida/parada, retorno de marcha, qualidade ruim e rejeição pelo CLP) e os scripts associados, seguindo o Exemplo 01 do plano `milpatec-core\outputs\plano-repo-scada.md`.

## Arquivos

| Arquivo | Papel |
| :--- | :--- |
| `XcBomba_scripts.vbs` | Exportação de scripts do E3Studio: comando, retorno, qualidade ruim e rejeição pelo CLP. |
| `gerar_objetos_e3.vbs` | Gerador de objetos faceplate via `Screen.AddObject` (dentro do E3Studio/E3Viewer). |
| `test_bomba_e3_artifacts.py` | Suíte `pytest`: valida encoding `CP1252` e ausência de chamadas inseguras. |

## Regras

- O **CSV** de tags é gerado pelo `Software/sync/sync_tags.py` a partir de `Software/sync/tags_canonical.yaml`; **não** é criado aqui duplicado (`tags_bomba.yaml`).
- Scripts `.vbs` usam encoding `CP1252` (convenção do `.gitattributes` do repositório).
- `Screen.AddObject` roda **dentro** do contexto do E3; nunca via `cscript.exe`.

## Como validar

```bash
python -m pytest Software/examples/01-elipse-e3-faceplate-bomba/test_bomba_e3_artifacts.py -v
```


## Evidências de Execução na Máquina Local (06/12/2026)

- **Suíte `pytest`:** **8/8 testes passaram** (`CP1252` round-trip, `Screen.AddObject`, ausência de chamadas inseguras e cobertura de comando/retorno/qualidade/rejeição).
- **Verificação ao vivo (`e3_live_mcp` + `E3DataAccess` COM):** [evidencias/e3_verificacao_local.json](evidencias/e3_verificacao_local.json) — confirma inspeção sem erros dos `.vbs` (`CP1252`) e `tags_e3.csv`, além de `Dispatch('E3DataAccess.E3DataAccessManager')` conectado com sucesso na estação com **Elipse E3** instalado (`ConnectionState: 1`).
- **Nota sobre captura de tela do `E3Studio.exe`:** ao tentar iniciar o `E3Studio.exe` a partir de terminal de agente não-interativo, o Windows retornou `"Não há suporte para o pedido"` (política de elevação/sessão interativa). Para visualizar e capturar prints da tela no desktop interativo:
  1. Abra `C:\Program Files\Elipse Software\Elipse E3\Bin\E3Studio.exe` manualmente e carregue uma cópia de `Demo\ElipseE3Demo.dom`.
  2. Importe `Software\sync\generated\tags_e3.csv` no Organizer e cole `gerar_objetos_e3.vbs` / `XcBomba_scripts.vbs` na tela/XControl.
  3. Execute o Domínio (`E3Run`) e pressione `PrintScreen` para registrar o `E3Viewer` em operação.

## Evidências da GUI (07/12/2026)

O Studio foi aberto com `RunAsInvoker` na cópia `%TEMP%\E3DemoRun\ElipseE3Demo.dom`; o domínio e o Dashboard padrão do Demo rodaram no Viewer. As capturas e os limites observados estão em [`evidencias/README.md`](evidencias/README.md). **Não** mostram a faceplate da bomba: as tags não foram importadas e os scripts permanecem sem a lógica operacional descrita no objetivo.

![Elipse E3 Studio com Organizer aberto](evidencias/e3_studio_organizer_demo.png)
*Figura 1 — Elipse E3 Studio (versão de demonstração) com o Domínio `ElipseE3Demo.dom` e o Organizer expandido (Bibliotecas, Telas, Drivers/OPC, Objetos de Dados, Banco de Dados e Alarmes).*

![Elipse E3 Viewer rodando ao vivo](evidencias/e3_viewer_demo_rodando.png)
*Figura 2 — Elipse E3 Viewer (`Elipse E3 Demo Application`) em execução ao vivo exibindo Dashboard, limites de alarmes e abas de operação/intertravamentos.*
